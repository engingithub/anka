# Future extension — WGSL compute on Anka64

**Status — design proposal.** An Anka64 program should be able to submit a portable compute shader and give it access to a specific range of data. The first proposed backend uses Naga and Apple Metal on an Apple Silicon host. The application sees an Anka device, a queue, buffer capabilities and completion events. The guest does not need to know whether the device is emulated or physical.

The current delivery priority remains [GNU nano on MCPUR2 and standalone QEMU](NANO_MILESTONE_ROADMAP.md). This proposal adds no prerequisite to nano, selects no ISA or syscall numbers, and changes no CPU, compiler, driver or dependency. Rendering, window presentation and a full WebGPU implementation are outside the first experiment.

## First workload

Start with a single compute entry point that doubles each unsigned 32-bit word in a selected buffer view. The C or Rust application submits WGSL as data. AnkaCC and the future guest Rust compiler need only call the same device service.

```wgsl
@group(0) @binding(0) var<storage, read_write> data: array<u32>;

@compute @workgroup_size(64)
fn main(@builtin(global_invocation_id) id: vec3<u32>) {
    let i = id.x;
    if (i < arrayLength(&data)) {
        data[i] = data[i] * 2u;
    }
}
```

WGSL will look familiar to Rust programmers. It uses `fn`, `let`, `var`, explicit scalar types, vectors and address spaces. A WGSL storage pointer is meaningful only within the shader's binding environment. It cannot convey a CPU pointer, a Fabric grant or a Metal object. WGSL has no general heap allocation or recursion. Loops can still consume excessive time, so validation alone gives no completion deadline.

**The first acceptance example uses a subrange.** Place 65 words between two sentinel words in a 268-byte object. Present only the 260 bytes beginning at offset 4. Stage that view at device offset zero. Dispatch two workgroups of 64. The shader must observe length 65. Invocations 0 through 64 double their words modulo 2³². The other 63 do nothing. Both sentinels and every other object must remain unchanged. Include `0x80000000 → 0` and `0xffffffff → 0xfffffffe` in the input.

This case distinguishes the authorized view from the parent allocation, the device allocation and the number of launched invocations. The workgroup size is a shader choice, subject to device admission. It is not a machine-wide constant.

## Proposed device boundary

```text
Anka64 C or Rust application
    │  WGSL module, entry point, binding views, workgroup counts
    ▼
Guest compute service and submission queue
    │  immutable request, authenticated requester, reserved resources
    ▼
Anka device controller and Fabric
    │  exact grants, input snapshot, private result staging
    ▼
Backend adapter ─── CPU reference for approved examples
    │
    └───────────── Naga → MSL → Metal compute pipeline
                          │
                completion and private result
                          ▼
       Anka validates the request and commits the output
                          │
                  requester completion
```

The proposed command ring transports requests. Its memory contents, a queue index and a completion interrupt grant no rights. Snapshot the descriptor and shader bytes once before validation. Version the command format and reject unknown operations, inconsistent lengths and unsupported features. The device controller owns the accepted copy until settlement.

| Guest operation | Authority and evidence required |
|---|---|
| Select a device and queue | Resolve an explicit device grant. Report the supported compute profile, features and selected limits. Return an unavailable result if the device is absent. |
| Prepare a pipeline | Bind immutable WGSL bytes, entry point, validated interface, compiler identity and selected device profile to a sealed pipeline handle. |
| Create or select a buffer view | Resolve a first-class, revocable handle to a live object, exact byte interval and permissions. Bind the device, owner and object incarnation. |
| Submit | Present queue and pipeline handles, binding records and workgroup counts. Capture the requesting process incarnation and allocate a unique request identity. |
| Wait, collect, cancel or release | Authenticate the requester and operation generation. Deliver one terminal outcome to the stored requester. Delay reuse until all outstanding device access has ceased. |

These operations describe semantics. Their names, encoding, queue transport and user library are open design choices. Keep Metal handles, host addresses, file descriptors and platform shader binaries private to the adapter.

### Fabric authority and memory

Reuse the existing [kernel capability resolution](../src/anka64/os.rs) checks for handle generation, membership of the exact authority in the process domain and current object generation. The [Fabric](../src/anka64/fabric.rs) operation `delegate_dma_span_from_authority_id` is the precedent for deriving a narrow memory grant. It checks a specific authority and memory object and excludes pointer-stack objects. A future device-buffer handle needs its own defined resolution and revocation rules.

For the first implementation, use a dedicated plain-data object and a private staging allocation. Require both read and write permission for the example. Reject protected pointer cells, code, private return state, capability tables and unapproved aliases. GPU-produced bytes must never mint authority. Route publication through Fabric's authorized write path, including its typed-cell invalidation rules.

For a view relative to a resolved grant, require `offset <= extent` and `length <= extent - offset` before computing the end. Check base addition, alignment, layout, access mode and all narrowing conversions independently. For this shader require at least four bytes and a multiple of four. Use a defined little-endian word layout. Reject zero-length bindings before translation or dispatch. An empty workload may complete locally under a separately specified no-work rule.

Acquire an exclusive lease for the writable span before taking its input snapshot. Account for aliases through other views or placements and earlier pending operations. Keep the lease through settlement. Zero unused staging bytes and expose only the logical view to the shader. The first profile has one writable output, so publication can use one checked span commit. Multiple independent writes would require a separate atomicity contract.

## Apple Silicon backend

Use WGSL as the portable source format. Naga's Rust frontend and MSL writer are candidates for the host adapter. SPIR-V is a possible output for a future Vulkan backend. Accepting guest-supplied SPIR-V, MSL or CUDA would require a separate admission design.

1. **Parse and validate.** Pin a reviewed Naga version with `wgsl-in` and `msl-out`. Parse with `naga::front::wgsl::parse_str` and validate the module using all validation checks and an explicit allowlist of capabilities. Restrict the initial profile to the approved compute kernel and its expected interface. Reject additional resources, unsupported features and mismatched workgroup geometry.
2. **Build the binding map.** Inspect the selected entry point's used resources and layouts. Assign each WGSL group and binding to an explicit Metal slot using `per_entry_point_map`. Reserve separate internal slots for size metadata. Reject collisions and missing bindings. Set `fake_missing_bindings` to false.
3. **Configure bounds behavior.** Set the relevant index and buffer policies explicitly. For the first profile require `ReadZeroSkipWrite` where supported and reject unsupported translations. `Restrict` can redirect an invalid write to an in-range element, which changes the result. The shader's explicit guard, the generated checks and the isolated allocation serve different purposes.
4. **Emit and inspect MSL.** Call `naga::back::msl::write_string` with validated module information and the chosen options. Check the selected entry's result in `TranslationInfo.entry_point_names`. Use the translated name to create the Metal function. The bridge supplies the slot map. The translation result reports entry-point names and errors.
5. **Compile and dispatch.** Use a maintained Rust Metal binding to compile the source into a Metal library, construct a compute pipeline, bind private resources, encode a command buffer and submit it. Metal performs the device compilation. Check device limits, command status and synchronization before reading back staged output. Propagate device loss or compilation failure to the controller.
6. **Cache cautiously.** Key compiled pipelines by source and entry point, translator version, target and driver compatibility, layout, features, mapping and bounds policies. Revalidate live grants on every submission. A cache hit confers no buffer rights.

For the example, a possible **private** mapping is Metal buffer slot 0 for data and slot 1 for Naga's size table. Supply **260 bytes**, never 65 elements or the parent object's 268 bytes. The size table follows the pinned writer's layout for globals with runtime arrays. Never infer that order from guest descriptor order. Validate that each logical size fits the backend field. Inspect generated MSL and test reordered bindings before admitting more complex layouts.

The reviewed Naga source defaults to unchecked indexing policies and permits fake missing bindings by default. Using its defaults as a sandbox would be unsafe. Treat the translator, host driver and device as part of the prototype's trusted implementation. Start with reviewed kernels. Before accepting arbitrary shaders, assess compiler isolation, driver faults, resource exhaustion, reset guarantees and side channels. No performance or isolation claim follows from translation alone.

## Completion, cancellation and cleanup

| State or event | Required behavior |
|---|---|
| Rejected before acceptance | Release provisional reservations. Publish no output. |
| Accepted or running | Keep the snapshot, exact grants, lease, staging storage and completion capacity charged. Prevent queue edits from changing the accepted operation. |
| Device reports success | Match the queue, request, device generation and requester. Revalidate output authority and the destination incarnation. Serialize this decision with cancellation and revocation. |
| Commit wins | Publish the checked result once and retain its outcome until collected. A later cancellation cannot rewrite success. |
| Cancellation, revocation or requester death wins before commit | Deny publication. Drain device work and discard private output. A cancellation request alone does not establish quiescence. |
| Timeout, reset or device loss | Suppress stale completions. If quiescence cannot be established, quarantine and continue charging the affected resources. Escalate to the device owner for recovery. |
| Quiescent and settled | Release each lease and reservation once. Deliver or retire the recorded outcome according to requester lifetime. Never route it to a reused process slot. |

A backend callback can report readiness. Only the Anka controller can authorize guest-visible publication. Keep separate records for the device finishing, Fabric committing and the requester collecting. With two jobs for the same client and driver, one completion cannot establish that the pair is quiescent.

### Configurable limits

Select and record a policy before admission. Bound source and IR size, translation work and time, pipeline cache bytes, outstanding requests, bindings, pinned and staged bytes, workgroup dimensions, invocation count, device time, recovery work and completion storage. Charge input and output staging separately where both exist. Reserve enough space for failure and cleanup before starting a job.

Check products before multiplication, including the three dispatch counts and the local workgroup size. Use the intersection of operator policy, validated backend features and hardware limits. Reject unrepresentable requests without truncation. Distinguish live reservations, retained cache or quarantine storage, cumulative work and per-dispatch geometry. A host timeout does not prove GPU work has stopped.

## Execution profiles and delivery

Follow [CPU execution profiles](CPU_EXECUTION_PROFILES.md). The guest service must work through a defined device interface without relying on a host Rust call from an application. The host bridge belongs behind that boundary.

| Profile | Proposed evidence |
|---|---|
| MCPUR | Reference request trace, Fabric checks and deterministic CPU results for the approved example. |
| Hosted QEMU | Verify the adapter against the same observable contract and record the hosted dependencies. |
| MCPUR2 | Exercise guest-owned queue submission, device discovery and completion through its own kernel and interrupt path. |
| Standalone QEMU | Exercise the same guest contract through a virtual device. Demonstrate independence from the hosted Anka kernel. |

Keep TRAP and ERET behavior specific to each machine. Compare final bytes, authority decisions, request ownership, outcomes and cleanup across profiles. Backend timing, private slot numbers and generated shader text may vary. A physical GPU or [FPGA implementation](RTL_FUTURE_WORK.md) would need independent DMA isolation and revocation evidence. Defer zero-copy mappings until those guarantees can be demonstrated.

## Kleis and Petri-net roadmap

Begin with the existing [generic device refinement](../theories/anka_generic_device_refinement.kleis), [finite NIC DMA](../theories/anka93e4_finite_nic_dma.kleis), [host backend boundary](../theories/anka93f_host_nic_backend.kleis), [multi-request quiescence](../theories/anka_multi_request_quiescence.kleis) and [event cancellation](../theories/anka110_native_event_cancellation_core.kleis) contracts. They supply precedents. GPU refinement remains future work.

| Stage | Acceptance evidence before progressing |
|---|---|
| Define the profile | Freeze one shader, its permitted resources, the byte layout, result semantics and error outcomes. Produce the CPU oracle and traces for the 65-word case. |
| Model authority in Kleis | Pair positive witnesses with explicitly disproved negations for grant attenuation, checked range arithmetic, exact binding sizes, stale handles, duplicate completions and non-amplification of rights. |
| Model concurrency in the Kleis Graph Editor | Represent request, queue credit, exclusive lease, staging, device work, cancellation, commit and release as places and transitions. Include two jobs, reordered completions, owner death, reset and a full queue. |
| Demonstrate the bridge | Compare CPU and Metal results for 1, 63, 64 and 65 words. Check sentinel preservation, incorrect resource maps, invalid size metadata, exact-fit and one-short budgets, and failure before publication. |
| Demonstrate independent guests | Repeat the agreed scenario on MCPUR2 and standalone QEMU. Record device identity, policy, shader and backend revisions, outcomes, resource balances and recovery traces separately. |

For the Petri net, check bounded ownership, conservation of queue credits, mutual exclusion of commit and cancellation, absence of double release, and workflow soundness. From every reachable accepted state there should be a path to proper settlement under stated recovery assumptions. Check for unintended deadlocks and dead transitions. Analyze indefinite device stalls separately. Progress requires explicit fairness and a functioning drain or reset mechanism. A quarantined buffer must remain unavailable while that assumption is false.

## Reference points

- [WGSL specification](https://www.w3.org/TR/WGSL/) and [WebGPU specification](https://www.w3.org/TR/webgpu/) for language, layouts and binding validation.
- [Anka kernel handle resolution](https://github.com/engingithub/anka/blob/9de30a7f9c95989521ea1a04fda2e83526899db3/src/anka64/os.rs#L1803-L1834) and [Fabric delegation](https://github.com/engingithub/anka/blob/9de30a7f9c95989521ea1a04fda2e83526899db3/src/anka64/fabric.rs#L940-L994) at the reviewed Anka revision.
- Naga source at [a0c9d51](https://github.com/gfx-rs/wgpu/tree/a0c9d51b7b2e08407b077462542eecdcc1e4a934/naga). Review [bounds policies](https://github.com/gfx-rs/wgpu/blob/a0c9d51b7b2e08407b077462542eecdcc1e4a934/naga/src/proc/index.rs#L39-L108), [entry-point resources](https://github.com/gfx-rs/wgpu/blob/a0c9d51b7b2e08407b077462542eecdcc1e4a934/naga/src/back/msl/mod.rs#L154-L169), [MSL options](https://github.com/gfx-rs/wgpu/blob/a0c9d51b7b2e08407b077462542eecdcc1e4a934/naga/src/back/msl/mod.rs#L305-L347) and [translation results](https://github.com/gfx-rs/wgpu/blob/a0c9d51b7b2e08407b077462542eecdcc1e4a934/naga/src/back/msl/mod.rs#L829-L845) again when selecting a release.
- [Metal compute pipelines](https://developer.apple.com/documentation/metal/mtlcomputepipelinestate) for the Apple backend.

The design began with a discussion of WGSL, Naga and a Metal bridge. The restricted compute profile, staged publication and acceptance sequence are proposed engineering choices. The project has yet to select an implementation milestone.
