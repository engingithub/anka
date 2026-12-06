//! Fixed compiler trace storage and synchronous provenance-read retirement.
//! The selected bound is charged before allocation and immutable after install.
use super::*;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct CompilerTraceConfig { records: usize }
impl Default for CompilerTraceConfig {
    fn default() -> Self { Self { records: 4096 } }
}
impl CompilerTraceConfig {
    pub(crate) const FAULTS: usize = 128;
    pub(crate) fn new(records: usize) -> Result<Self, ()> {
        // The lower bound retains headroom for a 256-instruction compiler slice.
        if !(4096..=262144).contains(&records) { return Err(()); }
        Ok(Self { records })
    }
    pub(crate) fn records(self) -> usize { self.records }
    pub(crate) fn storage_charge(self) -> Option<u64> {
        // Scalar CPU reads are inline; protected writes hold at most 16 bytes.
        // One synchronous provenance read has separately bounded 4096-byte
        // payload and returned copy. Neither survives in the trace directory.
        let stride=std::mem::size_of::<Transaction>().checked_add(16)?;
        let bytes=self.records.checked_mul(stride)?
            .checked_add(Self::FAULTS.checked_mul(std::mem::size_of::<FaultRecord>())?)?
            .checked_add(8192)?;
        u64::try_from(bytes).ok()
    }
    #[cfg(test)]
    pub(crate) fn with_test_override(self) -> Result<Self, String> {
        match std::env::var("ANKA_SERVICE_TRACE_RECORDS") {
            Ok(value)=>Self::parse(&value),
            Err(std::env::VarError::NotPresent)=>Ok(self),
            Err(_)=>Err("ANKA_SERVICE_TRACE_RECORDS: invalid Unicode".into()),
        }
    }
    #[cfg(test)]
    fn parse(value:&str) -> Result<Self,String> {
        if value.is_empty() || !value.bytes().all(|b|b.is_ascii_digit()) {
            return Err("ANKA_SERVICE_TRACE_RECORDS: expected unsigned decimal 4096..262144".into());
        }
        let records=value.parse().map_err(|_|"ANKA_SERVICE_TRACE_RECORDS: integer overflow")?;
        Self::new(records).map_err(|_|"ANKA_SERVICE_TRACE_RECORDS: expected 4096..262144".into())
    }
}

pub(crate) struct CompilerTraceStorage {
    config: CompilerTraceConfig,
    transactions: Vec<Transaction>,
    faults: Vec<FaultRecord>,
}
impl Fabric {
    /// Caller holds the storage reservation before invoking this allocator.
    /// Failure drops temporary vectors without installing a partial profile.
    pub(crate) fn prepare_compiler_trace(&self, config:CompilerTraceConfig)
        -> Result<CompilerTraceStorage,()> {
        if self.compiler_trace_config.is_some() || !self.transactions.is_empty() || !self.fault_log.is_empty() {
            return Err(());
        }
        let mut transactions=Vec::new();
        transactions.try_reserve_exact(config.records()).map_err(|_|())?;
        let mut faults=Vec::new();
        faults.try_reserve_exact(CompilerTraceConfig::FAULTS).map_err(|_|())?;
        if transactions.capacity()!=config.records() || faults.capacity()!=CompilerTraceConfig::FAULTS {
            return Err(());
        }
        Ok(CompilerTraceStorage {config,transactions,faults})
    }
    pub(crate) fn install_compiler_trace(&mut self, storage:CompilerTraceStorage) {
        // Exclusive configure path; no execution or fallible work intervenes.
        assert!(self.compiler_trace_config.is_none() && self.transactions.is_empty() && self.fault_log.is_empty());
        self.compiler_trace_config=Some(storage.config);
        self.transactions=storage.transactions;
        self.fault_log=storage.faults;
    }
    pub(super) fn compiler_trace_records(&self) -> usize {
        self.compiler_trace_config.unwrap_or_default().records()
    }

    /// A sealed provenance reader needs returned bytes, not a retained trace
    /// index. Run the ordinary authorization/translation/commit path, then pop
    /// ONLY this call's terminal tail. Earlier FETCH/fault evidence is untouched.
    pub(crate) fn read_compiler_provenance_chunk(&mut self, request:MemoryRequest)
        -> Result<Vec<u8>,()> {
        let limit=self.compiler_trace_records();
        if request.kind!=AccessKind::Read || request.width!=Width::Byte
            || !(1..=4096).contains(&request.length)
            || !self.agents.get(&request.context.agent).is_some_and(|a|matches!(a.kind,AgentKind::Cpu(_)))
            || !self.compiler_provenance_quiescent() || self.next_tx_id==u64::MAX
            || self.transactions.len()>=limit || self.transactions.capacity()>limit {
            return Err(());
        }
        // Non-admitted test/legacy publication callers may have no reserved
        // vector. Reserve just one slot and check its actual capacity BEFORE use.
        self.transactions.try_reserve_exact(1).map_err(|_|())?;
        if self.transactions.capacity()>limit { return Err(()); }
        let prefix=self.transactions.len();
        let result=self.execute_read(request).map_err(|_|());
        debug_assert_eq!(self.transactions.len(),prefix+1);
        debug_assert!(self.transactions[prefix].state.is_terminal());
        self.transactions.pop();
        // execute_read returned an owned observation/fault. Its unexported index
        // is dead; monotonic next_tx_id and any fault record are retained.
        result
    }
}

#[cfg(test)]
mod tests;
