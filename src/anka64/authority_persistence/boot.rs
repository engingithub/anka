//! Full-width boot authority types. This is an instantiation of the same
//! persistence transition rules, not a mapping from external identities to words.
//! The old numeric wire protocol cannot encode or decode these records.
use super::*;
pub(crate) type Id = [u8; 32];
pub(crate) const ZERO: Id = [0; 32];
pub(crate) type Context = TypedContext<Id>;
pub(crate) type Access = TypedAccess<Id>;
pub(crate) type Request = TypedRequest<Id>;
pub(crate) type State = TypedState<Id>;
pub(crate) type Enrollment = TypedEnrollment<Id>;
pub(crate) type Outcome = TypedOutcome<Id>;
pub(crate) mod file;
#[cfg(test)] mod tests;
