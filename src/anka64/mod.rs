//! Anka64 architectural state model.
//!
//! Defines the state space of the machine before register counts,
//! opcode fields, or assembly syntax:
//!
//!   S = (C, A, D, O, T, M, F, E)
//!
//! where:
//!   C = CPU core states
//!   A = non-CPU agent states
//!   D = protection domains
//!   O = object table
//!   T = translation/placement state
//!   M = physical memory
//!   F = transaction/fabric state
//!   E = pending external events
//!
//! The state model is the formal contract: the machine is what
//! these types say it is.

pub mod state;
pub mod fabric;
pub mod placement;
pub mod dev_shell;
pub mod dev_compiler;
mod compiler_run_config;
pub mod aom;
pub mod ankald;
pub mod source_bundle;
pub mod cc2_fixed_point;
pub mod userspace_rebuild;
pub mod dev_runner;
#[cfg(test)]
mod execution_debug;
pub mod dev_monitor;
pub mod desc;
pub mod isa;
pub mod atomic;
pub mod core;
pub mod cc;
pub mod os;
pub mod guest_compiler;
#[cfg(test)]
mod bootstrap_tests;
#[cfg(test)]
mod ethernet_tests;
#[cfg(test)]
mod arp_tests;
#[cfg(test)]
mod ipv4_icmp_tests;
#[cfg(test)]
mod udp_tests;
#[cfg(test)]
mod tcp_tests;
#[cfg(test)]
mod socket_tests;
#[cfg(test)]
mod http_tests;
#[cfg(test)]
mod ankacc2_tests;
#[cfg(test)]
mod aom_tests;
#[cfg(test)]
mod compact_tests;
#[cfg(test)]
mod ankald_tests;
#[cfg(test)]
mod source_bundle_tests;
pub mod multicore;
pub mod ankad;
pub mod system_image;
pub mod block;
pub mod nic;
pub mod host_net;

pub mod scoped_pointers;
pub mod structures;

pub mod pointer_frames;

pub mod compiler_adapter;

pub mod rebuild;

// Host laboratory control-path probe; never a production authority provider.
pub mod keycloak_control;
// Host dependency diagnostics; never boot permission or attempt consumption.
pub mod boot_readiness;
pub mod installation_enrollment;

// Phase 10.10 reference core; not yet wired into Kernel admission or boot.
pub(crate) mod authority_persistence;

/// Hosted user installation entry point; production enrollment/boot remain unavailable.
pub mod setup;

#[cfg(any(target_os="linux",target_os="macos"))]
pub(crate) mod hosted_boot;

/// Explicit host-side ordinary-file acceptance witness, not guest execution.
pub mod ordinary_files_demo;
pub mod file_snapshots_demo;
pub mod guest_files_demo;
pub mod directories_demo;
pub mod file_tools;

pub(crate) mod static_storage;

mod calls;
