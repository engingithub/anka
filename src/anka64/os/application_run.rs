//! Bounded receipt-authorized application realm; never a general OS policy.
use super::*;
pub(crate) const OUTPUT_BYTES:usize=65536;
pub(crate) const INPUT_BYTES:usize=65536;
pub(crate) const IO_CHUNK:usize=4096;
pub(super) struct ApplicationRunEnvelope { pub(super) spawned:bool, pub(super) socket:bool, pub(super) last_socket:Option<(u64,u64,u64)>, pub(super) trace_records:usize }
pub(crate) fn output_fits(used:usize,count:u64)->bool {
    used<=OUTPUT_BYTES && count<=IO_CHUNK as u64 && count<=(OUTPUT_BYTES-used) as u64
}
impl Kernel {
    pub(crate) fn prepare_application_run(&mut self,trace_records:usize)->Result<(),String> {
        // Init, cleanup worker, then exactly one child via ordinary SYS_SPAWN.
        if self.application_run.is_some() || self.socket_endpoint.is_some() || self.processes.len()!=2
            || !self.is_heap_service_process(1) || self.processes[0].core.protected_application()
            || !self.byte_output.is_empty() || self.fabric.timer.is_some()
            || !self.device_registry.devices.is_empty() {return Err("application realm is not an idle supervisor plus cleanup worker".into());}
        Fabric::application_trace_storage_bytes(trace_records)?;
        self.byte_output.try_reserve_exact(OUTPUT_BYTES).map_err(|_|"application output reservation failed".to_string())?;
        if self.byte_output.capacity()>OUTPUT_BYTES {return Err("application output capacity exceeds its envelope".into());}
        self.fabric.prepare_application_trace(trace_records)?;
        self.application_run=Some(ApplicationRunEnvelope{spawned:false,socket:false,last_socket:None,trace_records});
        Ok(())
    }
    pub(crate) fn application_select_realm(&self)->bool {self.application_run.is_some()}
    pub(crate) fn take_socket_call(&mut self)->Option<(u64,u64,u64)> {
        self.application_run.as_mut()?.last_socket.take()
    }
    pub(super) fn application_run_step_ok(&mut self,idx:usize)->bool {
        let Some(trace_records)=self.application_run.as_ref().map(|r|r.trace_records) else {return false;};
        self.processes.len()<=3 && self.fabric.timer.is_none()
            && self.device_registry.devices.is_empty()
            && self.fabric.agents.values().all(|a|matches!(a.kind,AgentKind::Cpu(_)))
            && self.processes[idx].core.protected_execution_depth_ok(
                self.fabric.structure_limits.application_live_locals,self.fabric.structure_limits.call_depth)
            && self.fabric.collect_application_run_trace(trace_records)
            && self.byte_output.capacity()<=OUTPUT_BYTES
    }
    pub(super) fn application_run_syscall_allowed(&mut self,idx:usize)->bool {
        if self.processes[idx].core.protected_application() {
            return self.processes[idx].core.protected_syscall_image().is_some_and(|(w,_)|
                if self.application_run.as_ref().is_some_and(|r|r.socket) {
                    matches!(w[0],SYS_ABORT|SYS_SOCKET_RECV|SYS_SOCKET_SEND|SYS_MALLOC|SYS_FREE|SYS_REALLOC|SYS_ALLOC_LAYOUT|SYS_LITERAL|SYS_BYTE_CHECK|SYS_BYTE_PAIR|SYS_STRING_STATE|SYS_AGGREGATE|SYS_LOCALE_REF|SYS_LOCALE_VALUE|SYS_STDIO_REF|SYS_STDIO_IO)
                        || (w[0]==SYS_SOCKET_SHUT_WR && self.application_select(idx))
                        || (w[0]==SYS_READ_BYTES && self.application_artifact_input(idx))
                        || (w[0]==SYS_WRITE && self.application_download_output(idx,w[4]))
                        || (w[0]==SYS_EXIT && self.socket_exit_drained(idx))
                } else {
                    matches!(w[0],SYS_ABORT|SYS_GETPID|SYS_TIME|SYS_SCREEN|SYS_ARGUMENTS|SYS_EXIT|SYS_WRITE|SYS_READ_BYTES|SYS_MALLOC|SYS_FREE|SYS_REALLOC|SYS_ALLOC_LAYOUT|SYS_LITERAL|SYS_BYTE_CHECK|SYS_BYTE_PAIR|SYS_STRING_STATE|SYS_AGGREGATE|SYS_LOCALE_REF|SYS_LOCALE_VALUE|SYS_STDIO_REF|SYS_STDIO_IO)
                        || (matches!(w[0],SYS_FILE_REF|SYS_FILE_IO|SYS_FILE_RESULT)
                            && (self.guest_file_binding_current(idx) || self.guest_directory_binding_current(idx)))
                });
        }
        if idx!=0 {return false;}
        match self.processes[idx].core.r[R0 as usize] {
            SYS_EXIT|SYS_WAIT=>true,
            SYS_SPAWN=>{
                let e=self.application_run.as_mut().unwrap();
                if e.spawned || self.processes.len()!=2 {return false;}
                e.spawned=true;true
            },
            _=>false,
        }
    }
}
#[cfg(test)]
mod tests;

// TC192. Strictly increasing bytewise names make duplicate rejection
// linear without an auxiliary index. One empty record terminates the image.
pub(crate) fn valid_environment(bytes: &[u8]) -> bool {
    if bytes.len() > INPUT_BYTES || bytes.last() != Some(&0) { return false; }
    let body = &bytes[..bytes.len()-1];
    if body.is_empty() { return true; }
    if body.last() != Some(&0) { return false; }
    let mut previous: &[u8] = &[];
    for record in body[..body.len()-1].split(|b| *b == 0) {
        let Some(eq) = record.iter().position(|b| *b == b'=') else { return false; };
        let name = &record[..eq];
        if name <= previous { return false; }
        previous = name;
    }
    true
}

#[cfg(test)]
#[test]
fn tc192_environment_framing_and_capacity() {
    assert!(valid_environment(b"\0"));
    assert!(valid_environment(b"A=\0AA=x=y\0a=\xff\0\0"));
    for malformed in [b"".as_slice(), b"\0\0", b"=v\0\0", b"A\0\0", b"A=x\0",
                      b"A=x\0\0B=z\0\0", b"A=x\0A=y\0\0", b"B=y\0A=x\0\0"] {
        assert!(!valid_environment(malformed));
    }
    let mut full = vec![b'x'; INPUT_BYTES];
    full[1] = b'=';
    full[INPUT_BYTES-2..].fill(0);
    assert!(valid_environment(&full));
    full.insert(2, b'x');
    assert!(!valid_environment(&full));
}
