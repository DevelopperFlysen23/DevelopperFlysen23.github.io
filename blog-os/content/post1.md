---
title: Designing a Bounded Real-Time Scheduler
date: 2024-03-12
---

# Designing a Bounded Real-Time Scheduler

Real-time embedded systems require predictable task execution. A scheduler that
cannot bound its worst-case latency is unsuitable for safety-critical control
loops. This post describes a cooperative scheduler with a fixed priority table.

## Why preemption matters

A purely cooperative scheduler only switches when a task yields. Under load,
that is unpredictable. We instead use **preemptive fixed-priority** scheduling
so the highest-priority ready task always runs.

## A minimal priority table

The table below maps task identifiers to priorities. Lower numbers run first.

```c
typedef struct {
    uint8_t id;
    uint8_t priority;
    void (*handler)(void);
} task_t;

static const task_t tasks[] = {
    { 0, 1, read_sensors },
    { 1, 2, control_law },
    { 2, 3, write_log },
};
```

## Measuring jitter

We measure scheduler jitter by timestamping task release with a hardware timer.
The difference between expected and observed release is the jitter window.

- Record the expected tick in microseconds.
- Capture the actual release timestamp.
- Report the absolute delta over a long run.

The result guides clock gating and interrupt configuration.
