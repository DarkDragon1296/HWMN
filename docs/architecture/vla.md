# `buffers::VLA<T>`

`VLA<T>` is the project’s owning, contiguous, dynamically allocated fixed-size
buffer. It has a pointer and a length, but no capacity or growth operations.
The allocation remains fixed during normal element access; copy assignment may
replace it when assigning a differently sized buffer.

## Relationships

- `mat::SqMatrixBf<T>` stores its matrix values in one `VLA<T>`.
- `mat::SqMatrixJg<T>` stores values in a `VLA<T>` and row offsets in a
  `VLA<size_t>`.

## Implementation

The storage is allocated with `new T[n]`: elements are default-constructed,
then populated by assignment. Consequently, `T` must be default-initializable.
This design supports move-only elements when constructed from an appropriate
range, but does not support non-default-initializable element types.

## Constraints and exception guarantees

`VLAStorageElement` requires a default-initializable type with a non-throwing
destructor. Operation-specific requirements are expressed separately:

- `VLAInputAssignable` constrains range construction, including assignment
  from the iterator reference and assignment from `T{}` for a short range’s
  remaining slots.
- `VLARepeatedAssignable` constrains copy operations and `create`, which
  repeat assignment from a value. Initializer-list construction also requires
  `VLAValueAssignable` because it may need to assign `T{}` to remaining slots.

Constructors that populate allocated storage hold it in `std::unique_ptr<T[]>`
until initialization succeeds. Copy assignment uses copy-and-swap to provide
the **strong guarantee**: if copying throws, the destination is unchanged.
`create` owns its allocation through a local `VLA` while filling, so unwinding
destroys the partially filled array. Cleanup and moves are `noexcept`; this
depends on the element destructor requirement.

Range construction uses a bounded iterator loop rather than `std::copy` or
`std::copy_n`: it must stop both at the destination size and at the source end,
and must work with single-pass input iterators. Remaining slots are assigned
fresh `T{}` values, rather than using `std::fill`, so move-only assignable
types can be used when the supplied range fills the buffer.

## Conventions

- Indexing is unchecked in release builds; `operator[]` only asserts bounds
  in debug builds.
- Empty buffers expose null `begin()` and `end()` pointers. Equality is
  supported, but algorithms that subtract null pointer iterators may not be
  safe. Tests avoid calling `std::distance` on an empty buffer.
- The range constructor uses one iterator type for both endpoints; a distinct
  sentinel type is not currently supported.
