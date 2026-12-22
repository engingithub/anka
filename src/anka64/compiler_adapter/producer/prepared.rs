//! One owned, immutable build result, scoped to its original live CC2 witness.
//! No import/deserialization, global cache, guest state or publication authority.
use super::*;
use crate::anka64::{compiler_run_config::CompilerRunConfig,
    source_bundle::PreprocessingPolicy, structures::StructureLimits};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct ConstructionPolicy {
    compiler: CompilerRunConfig,
    structures: StructureLimits,
    preprocessing: PreprocessingPolicy,
    linker: ankald::LinkerMemory,
    memory: crate::anka64::dev_compiler::memory::CompilerMemory,
    stdio: crate::anka64::os::stdio::StdioLimits,
}

impl ConstructionPolicy {
    fn selected() -> Result<Self, String> {
        let policy = Self {
            compiler: CompilerRunConfig::from_environment()?,
            structures: StructureLimits::from_environment()?,
            preprocessing: PreprocessingPolicy::from_environment()?,
            linker: ankald::LinkerMemory::producer_from_environment()
                .map_err(|e| format!("producer linker policy: {e:?}"))?,
            memory: crate::anka64::dev_compiler::memory::CompilerMemory::selected(true)
                .map_err(|e| format!("producer compiler memory policy: {e:?}"))?,
            stdio: crate::anka64::os::stdio::StdioLimits::selected()
                .map_err(|_| "invalid producer stdio policy".to_owned())?,
        };
        policy.compiler.source_policy().validate_preprocessing(policy.preprocessing.output_bytes)?;
        Ok(policy)
    }

    fn require_same(self, selected: Self) -> Result<(), String> {
        if self != selected {
            return Err(format!("prepared producer policy changed; rebuild explicitly: built={self:?} selected={selected:?}"));
        }
        Ok(())
    }
}

/// The borrow pins exact tools, sealed publication identities and current SOURCE
/// to this process's build. Private fields prevent substituting arbitrary bytes.
/// Each consumer must still reserve and admit its own compiler in its own realm.
pub(crate) struct PreparedProducer<'lineage> {
    lineage: &'lineage cc2_fixed_point::Cc2FixedPointWitness,
    policy: ConstructionPolicy,
    image: ankald::AnkaldLinkedImage,
}

impl<'lineage> PreparedProducer<'lineage> {
    pub(crate) fn build(lineage: &'lineage cc2_fixed_point::Cc2FixedPointWitness,
        authority: &dev_runner::DeveloperExecutionAuthority) -> Result<Self, String> {
        let policy = ConstructionPolicy::selected()?;
        let image = super::build(lineage, authority).map_err(|e| e.to_string())?;
        // Operator configuration is stable during a run. Detect changes across
        // construction rather than silently accepting a differently selected run.
        policy.require_same(ConstructionPolicy::selected()?)?;
        lineage.application_tools().map_err(|e| format!("producer lineage: {e:?}"))?;
        Ok(Self { lineage, policy, image })
    }

    pub(crate) fn image_for(&self, lineage: &cc2_fixed_point::Cc2FixedPointWitness)
        -> Result<&ankald::AnkaldLinkedImage, String> {
        if !std::ptr::eq(self.lineage, lineage) {
            return Err("prepared producer belongs to a different fixed-point witness".into());
        }
        lineage.application_tools().map_err(|e| format!("producer lineage: {e:?}"))?;
        self.policy.require_same(ConstructionPolicy::selected()?)?;
        Ok(&self.image)
    }

    pub(crate) fn check_realm_policy(&self, compiler: CompilerRunConfig,
        structures: StructureLimits, stdio: crate::anka64::os::stdio::StdioLimits) -> Result<(), String> {
        self.policy.require_same(ConstructionPolicy { compiler, structures, stdio, ..self.policy })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tc140_producer_reuse_policy_checks_effective_values() {
        let base = ConstructionPolicy::selected().unwrap();
        assert!(base.require_same(base).is_ok());
        let mut changed = base;
        changed.compiler.producer_source_bytes += 4096;
        assert!(base.require_same(changed).unwrap_err().contains("policy changed"));
        changed = base;
        changed.compiler.compile_dispatches += 1;
        assert!(base.require_same(changed).is_err());
        changed = base;
        changed.structures.compiler_stack_bytes += 4096;
        assert!(base.require_same(changed).is_err());
        changed = base;
        changed.preprocessing.output_bytes += 4096;
        assert!(base.require_same(changed).is_err());
        for index in 0..base.stdio.values.len() {
            changed=base;changed.stdio.values[index]+=1;
            assert!(base.require_same(changed).is_err());
        }
        // Exercise two valid distinct producer memory profiles without changing
        // process environment or relying on application/producer defaults differing.
        let text=include_str!("../../../../config/linker-memory.conf");
        let larger=text.lines().map(|line| {
            if let Some(value)=line.strip_prefix("producer_ram_bytes=") {
                format!("producer_ram_bytes={}",value.parse::<u64>().unwrap()+4096)
            } else { line.to_owned() }
        }).collect::<Vec<_>>().join("\n");
        let original=ConstructionPolicy { linker:ankald::LinkerMemory::parse(text).unwrap()[1], ..base };
        changed=ConstructionPolicy { linker:ankald::LinkerMemory::parse(&larger).unwrap()[1], ..base };
        assert!(original.require_same(changed).is_err());
        let text=include_str!("../../../../config/compiler-memory.conf");
        let larger=text.lines().map(|line| {
            if let Some(value)=line.strip_prefix("producer_ram_bytes=") {
                format!("producer_ram_bytes={}",value.parse::<u64>().unwrap()+4096)
            } else { line.to_owned() }
        }).collect::<Vec<_>>().join("\n");
        let original=ConstructionPolicy { memory:crate::anka64::dev_compiler::memory::CompilerMemory::parse(text).unwrap()[1], ..base };
        changed=ConstructionPolicy { memory:crate::anka64::dev_compiler::memory::CompilerMemory::parse(&larger).unwrap()[1], ..base };
        assert!(original.require_same(changed).is_err());
    }
}
