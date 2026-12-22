//! Operator-selected, validated NE147 reservation policy.
use super::{Entry, Error};
use std::{mem::size_of, path::Path};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Policy {
    pub records: usize,
    pub control_records: usize,
    pub owner_records: usize,
    pub owner_control_records: usize,
    pub channel_records: usize,
    pub global_bytes: usize,
    pub owner_bytes: usize,
    pub channel_bytes: usize,
    pub global_work: u64,
    pub owner_work: u64,
}

impl Policy {
    pub fn parse(source: &str) -> Result<Self, String> {
        let mut vals = std::collections::BTreeMap::new();
        for line in source.lines() {
            let line = line.split('#').next().unwrap_or("").trim();
            if line.is_empty() { continue; }
            let (name, value) = line.split_once('=').ok_or("NE147 policy: expected name=value")?;
            let name = name.trim();
            let v = value.trim().parse::<u64>().map_err(|_| format!("NE147 policy: invalid {name}"))?;
            if vals.insert(name, v).is_some() { return Err(format!("NE147 policy: duplicate {name}")); }
        }
        macro_rules! read {
            ($key:ident) => { vals.remove(stringify!($key)).ok_or_else(|| format!("NE147 policy: missing {}", stringify!($key)))? };
        }
        macro_rules! size {
            ($key:ident) => { usize::try_from(read!($key)).map_err(|_| format!("NE147 policy: {} exceeds host representation", stringify!($key)))? };
        }
        let p = Self {
            records:size!(records), control_records:size!(control_records),
            owner_records:size!(owner_records), owner_control_records:size!(owner_control_records),
            channel_records:size!(channel_records), global_bytes:size!(global_bytes),
            owner_bytes:size!(owner_bytes), channel_bytes:size!(channel_bytes),
            global_work:read!(global_work), owner_work:read!(owner_work),
        };
        if !vals.is_empty() { return Err(format!("NE147 policy: unknown fields {:?}", vals.keys())); }
        p.validate().map_err(|e| format!("NE147 policy incompatible: {e:?} {p:?}"))?;
        Ok(p)
    }
    pub fn selected() -> Result<Self, String> {
        match std::env::var_os("ANKA_NATIVE_EVENTS_CONFIG") {
            None => Self::parse(include_str!("../../../../config/native-events.conf")),
            Some(path) => {
                if path.is_empty() { return Err("ANKA_NATIVE_EVENTS_CONFIG must name a policy file".into()); }
                let source = std::fs::read_to_string(Path::new(&path))
                    .map_err(|e| format!("ANKA_NATIVE_EVENTS_CONFIG: {e}"))?;
                Self::parse(&source)
            }
        }
    }
    pub fn reserved_records(self) -> Option<usize> { self.records.checked_add(self.control_records) }
    pub fn reserved_bytes(self) -> Option<usize> { self.reserved_records()?.checked_mul(size_of::<Entry>()) }
    // One unit of fixed overhead plus a conservative bounded number of
    // complete arena passes. This is a charging schedule, not a time estimate.
    // Control/retirement use the separate bounded scheduler path.
    pub fn attempt_work(self) -> Option<u64> {
        u64::try_from(self.reserved_records()?).ok()?.checked_mul(32)?.checked_add(1)
    }
    pub(super) fn validate(self) -> Result<(), Error> {
        let size = size_of::<Entry>();
        if self.records < 2 || self.control_records == 0
            || self.owner_records < 2 || self.owner_records > self.records
            || self.owner_control_records == 0 || self.owner_control_records > self.control_records
            || self.channel_records == 0 || self.channel_records > self.owner_records
            || self.reserved_bytes().is_none_or(|n| n > self.global_bytes || n > isize::MAX as usize)
            || self.owner_bytes < 2*size || self.owner_bytes > self.global_bytes
            || self.channel_bytes < size || self.channel_bytes > self.owner_bytes
            || self.owner_work > self.global_work
            || self.attempt_work().is_none_or(|n| n > self.owner_work) {
            return Err(Error::Policy);
        }
        Ok(())
    }
}
