<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="bsynth" height="56">
</picture>

bsynth finds crash and timing bugs in locks, handoffs and queues, written in [Blood](https://blood-lang.org). It runs thousands of random timelines from one seed, then cuts a failing one down to the few steps that still break it. The same seed always gives the same failure.

Early work: it only tests the six models that ship with it, three broken and three fixed. It can't drive your own code yet.

## From failing run to proof

The seven kinds of failure found in 10,000 timelines of each broken model, at the default seed. Fewer steps are better.

<!-- picture -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/proofs-dark.svg">
  <img src="docs/proofs-light.svg" alt="Steps in the failing run, then steps left in the proof. Lock file cut short by a crash: 26 to 2. Two owners of one lock: 25 to 4. Two owners of one lane: 28 to 2. Handoff file cut short by a crash: 15 to 2. Lane left with no owner: 9 to 3. Job record cut short by a crash: 26 to 3. Job applied twice: 25 to 5." width="760">
</picture>
<!-- end picture -->

Each proof came out identical in 100 replays. The three fixed models ran 50,000 timelines each without a failure.

This is the whole proof for two owners of one lock:

```
1. [t=0ms]   LockAcquire(worker=2)
2. [t=100ms] Tick(+100ms)
3. [t=100ms] LockAcquire(worker=0)
4. [t=100ms] LockWriteProtected(worker=2)  // VIOLATION: DUAL_LOCK_OWNER
```

Worker 2's lease runs out, worker 0 takes the lock, and worker 2 writes anyway.

Speed depends on the model: 124,000 to 800,000 timelines a second in 2.1 MiB of memory. Those are medians of 11 rounds on an Apple Silicon Mac that was busy with other work. [Earlier single runs](STATUS.md) were faster.

## Build

```sh
blood build --release -o bsynth    # needs Blood 0.0.23; makes a 441 KiB binary
```

## Use

```sh
./bsynth models                                                       # list the six models
./bsynth hunt   --model lock-lease-buggy                              # look for failures; exits 1 if it finds one
./bsynth replay --model lock-lease-buggy --seed 0x3f80a3e1d904ee28    # show the proof above again
./bsynth brief  --model lock-lease-buggy --seed 0x3f80a3e1d904ee28    # write it up for whoever fixes it
```

`--json` works on all four.

[Design](DESIGN.md) · [Plan](PLAN.md) · [Status](STATUS.md)

## License

[MIT](LICENSE).
