//! Host resource policy, independent of guest request/manifest formats.
use super::*;
use crate::anka64::placement::page_ceil;
use std::io::Read;

const DEFAULT_POLICY: &str = include_str!("../../../config/linker-memory.conf");
const LARGE_POLICY: &str = include_str!("../../../config/linker-memory-large.conf");
const FIELDS: [&str; 5] = ["ram_bytes", "virtual_bytes", "placement_base", "placement_bytes", "stack_bytes"];

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct LinkerMemory {
    pub(super) ram_bytes: u64,
    pub(super) virtual_bytes: u64,
    pub(super) placement_base: u64,
    pub(super) placement_bytes: u64,
    pub(super) stack_bytes: u64,
}

#[derive(Debug, PartialEq, Eq)]
pub(super) struct MemoryRequirements {
    pub placed_bytes: u64,
    pub virtual_end: u64,
    pub publication_bytes: u64,
}

impl LinkerMemory {
    #[cfg(test)]
    pub(super) fn defaults(producer: bool) -> Self {
        Self::parse(DEFAULT_POLICY).expect("checked-in linker memory policy")[usize::from(producer)]
    }

    pub(crate) fn application_from_environment(profile: ApplicationLinkProfile) -> Result<Self, AnkaldError> {
        Self::for_profile(profile.internal())
    }

    pub(crate) fn producer_from_environment() -> Result<Self, AnkaldError> {
        Self::selected(true)
    }

    pub(super) fn selected(producer: bool) -> Result<Self, AnkaldError> {
        Self::for_profile(if producer { LinkProfile::CompilerAbi2 } else { LinkProfile::Application })
    }

    // Explicit selections are authoritative, including a smaller pool.
    pub(super) fn for_profile(profile: LinkProfile) -> Result<Self, AnkaldError> {
        let producer = profile == LinkProfile::CompilerAbi2;
        let text = match std::env::var_os("ANKA_LINKER_MEMORY_CONFIG") {
            None if profile == LinkProfile::LargeApplication => LARGE_POLICY.to_owned(),
            None => DEFAULT_POLICY.to_owned(),
            Some(path) => {
                // Bound configuration input, not executable resource policy.
                let mut text = String::new();
                std::fs::File::open(&path).and_then(|file| file.take(8193).read_to_string(&mut text))
                    .map_err(|e| AnkaldError::InvalidRunConfig(format!("ANKA_LINKER_MEMORY_CONFIG {path:?}: {e}")))?;
                text
            }
        };
        Ok(Self::parse(&text).map_err(AnkaldError::InvalidRunConfig)?[usize::from(producer)])
    }

    pub(crate) fn parse(text: &str) -> Result<[Self; 2], String> {
        if text.len() > 8192 { return Err("linker memory config exceeds 8192 bytes".into()); }
        let mut values = [None; 11];
        for line in text.lines() {
            if line.is_empty() || line.starts_with('#') { continue; }
            let (key, value) = line.split_once('=').ok_or("linker memory config: expected key=unsigned_decimal")?;
            let index = if key == "version" { 0 } else {
                let (prefix, field) = key.split_once('_').ok_or_else(|| format!("linker memory config: unknown key {key}"))?;
                let group = match prefix { "application" => 0, "producer" => 1,
                    _ => return Err(format!("linker memory config: unknown key {key}")) };
                1 + group * 5 + FIELDS.iter().position(|name| *name == field)
                    .ok_or_else(|| format!("linker memory config: unknown key {key}"))?
            };
            if values[index].is_some() { return Err(format!("linker memory config: duplicate {key}")); }
            if value.is_empty() || !value.bytes().all(|b| b.is_ascii_digit()) {
                return Err(format!("linker memory config: {key} must be unsigned decimal without whitespace"));
            }
            values[index] = Some(value.parse::<u64>().map_err(|_| format!("linker memory config: {key} overflows u64"))?);
        }
        if values.iter().any(Option::is_none) { return Err("linker memory config: all eleven keys are required".into()); }
        let values = values.map(Option::unwrap);
        if values[0] != 1 { return Err("linker memory config: expected version=1".into()); }
        let profiles: [Self; 2] = std::array::from_fn(|i| {
            let at = 1 + i * 5;
            Self { ram_bytes: values[at], virtual_bytes: values[at + 1], placement_base: values[at + 2],
                placement_bytes: values[at + 3], stack_bytes: values[at + 4] }
        });
        for (name, profile) in ["application", "producer"].iter().zip(profiles.iter()) {
            profile.validate().map_err(|e| format!("linker memory config: {name}: {e}"))?;
        }
        Ok(profiles)
    }

    pub(super) fn validate(self) -> Result<(), String> {
        for (name, n) in FIELDS.iter().zip([self.ram_bytes, self.virtual_bytes, self.placement_base,
            self.placement_bytes, self.stack_bytes]) {
            if n == 0 || n % PLACEMENT_PAGE_SIZE != 0 || n > isize::MAX as u64 {
                return Err(format!("{name} must be positive page-aligned representable bytes"));
            }
        }
        if self.virtual_bytes <= ANKALD_CONTROL_VADDR {
            return Err("virtual_bytes must extend beyond the fixed linker control address".into());
        }
        let end = self.placement_base.checked_add(self.placement_bytes)
            .and_then(|n| n.checked_add(self.stack_bytes))
            .and_then(|n| n.checked_add(ANKALD_TRAP_SIZE))
            .ok_or("placement/stack/trap end overflows")?;
        if end > self.ram_bytes {
            return Err(format!("ram_bytes={} cannot contain placement pool, stack and trap ending at {end}", self.ram_bytes));
        }
        Ok(())
    }

    // Exact page-rounded live transport. Publication keeps that transport alive
    // while creating a separate sealed image and two application launch pages.
    // No Fabric or guest allocation occurs before this check.
    pub(super) fn check_layout(self, label: &str, tool: u64, control: u64, scratch: u64,
        inputs: impl Iterator<Item = u64>, publication_limit: Option<u64>) -> Result<MemoryRequirements, AnkaldError> {
        self.validate().map_err(AnkaldError::InvalidRunConfig)?;
        let page = |n| page_ceil(n).map_err(|_| AnkaldError::SizeOverflow);
        let mut placed = 0u64;
        for n in [tool, control, scratch].into_iter().chain(inputs) {
            placed = placed.checked_add(page(n)?).ok_or(AnkaldError::SizeOverflow)?;
        }
        let publication = match publication_limit {
            Some(limit) => page(scratch.min(limit))?.checked_add(2 * PLACEMENT_PAGE_SIZE)
                .ok_or(AnkaldError::SizeOverflow)?,
            None => 0,
        };
        let peak = placed.checked_add(publication).ok_or(AnkaldError::SizeOverflow)?;
        let virtual_end = ANKALD_CONTROL_VADDR.checked_add(placed)
            .and_then(|n| n.checked_add(self.stack_bytes))
            .and_then(|n| n.checked_add(ANKALD_TRAP_SIZE)).ok_or(AnkaldError::SizeOverflow)?;
        if peak > self.placement_bytes {
            return Err(AnkaldError::MemoryBudgetExceeded(format!(
                "ANKA_LINKER_MEMORY_CONFIG {label}_placement_bytes: required={peak} available={} transport={placed} publication={publication} scratch={scratch}", self.placement_bytes)));
        }
        if virtual_end > self.virtual_bytes {
            return Err(AnkaldError::MemoryBudgetExceeded(format!(
                "ANKA_LINKER_MEMORY_CONFIG {label}_virtual_bytes: required_end={virtual_end} available={}", self.virtual_bytes)));
        }
        Ok(MemoryRequirements { placed_bytes: placed, virtual_end, publication_bytes: publication })
    }
}

#[cfg(test)]
mod tests;
