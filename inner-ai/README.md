# Matrix.ai · Inner AI

**Three small loops learn repeating binary patterns while their readings arrive out of order.** Use the [standalone HTML file](./Matrix-Inner-AI.html) for free. Choose **Download raw file** on GitHub, then open the saved file in a browser with JavaScript enabled. The app reads a [1,000-byte text model](./InnerAI.txt) embedded inside it. The file includes its own code, examples and checks. It has no network calls, accounts, API keys, analytics or persistent input history.

### A one-minute experiment

1. Keep **Phase lock**, **Periods 5, 6 and 7** and **120°**. Select **Finish run**. All 666 packets should have the correct offset. After 36 learning beats, 630 predictions should be correct.
2. Select **Wrong anchor** and finish again. The predictor can still score 630/630 while every packet has the wrong label. The three loops have exchanged identities. A high prediction score cannot certify alignment.
3. Select **Hold beat 2** and finish. One result comes out and eleven wait. Release beat 2 and finish again. The ordered result catches up.
4. Switch to **Your keys**. Try repeating `100`, then change the pattern. Each guess appears before the next key. This mode scores from the first input.

This is a finite-state next-bit learner. It has no language model. “Inner AI” is the project name. The code here is a new application of a three-phase construction. The private Matrix.ai simulator and manuscript are separate.

## Where the three loops come from

Andrei Ursachi, *Prime Harmonics and the Riemann Hypothesis*, edition 2.3, SH3 equation (2) and SH6, uses the offsets D = {0, 1, 5}. At a step of 2π/3 they sample three directions, equally spaced on a circle. In particular, for any common phase, at least one of the three negative cosines is at least 1/2. One direction must be within 60° of π.

Here we reuse only this spacing. The following timing rule, learner and measurement model are engineering choices. The program evaluates no prime sums and establishes no conclusion about RH. Replacing 5 with 2 gives the same ideal angles in this application.

Let r be a zero-based round and h a positive integer. A source D has phase angle 2πhD/3. Advance the reference by one third of a turn per beat. The source reaches zero at slot j satisfying

    j = (−hD) mod 3
    t = 3r + j

| h | Order at slots 0, 1, 2 | Result |
| --- | --- | --- |
| 1 | D0, D5, D1 | Three distinct positions |
| 2 | D0, D1, D5 | Reversed order |
| 3 | All at zero | Reject the collision |

The three loops can progress independently. Each loop uses only its own previous observations. The adapter buffers an early packet until earlier rounds of **that loop** have been processed. It scores the old state, applies the input once and releases completed results only in global sequence. Updates in separate loops commute. Induction on each loop’s local round gives the same predictions as ordered processing.

A packet needs a round and a loop label, or a phase measurement from which that label can be recovered. The system can tolerate reordered delivery without a common arrival clock. It still needs meaningful round numbers. It never makes a missing packet disappear. With a 12-slot window, packets beyond the window require a retry. A permanent gap stalls ordered output. Duplicate and stale inputs do not train the model twice.

## Recovering labels from noisy phase

In **Phase lock**, the receiver gets only a round, a packet ID assigned after shuffling, a measured angle and a bit. A separate evaluator has the true label. The synthetic source obeys the following degree-based model.

    angle = φ(r) + 120° hD + error
    φ(r) = 18° + 7° r
    |error| ≤ 16°

Each complete round contributes three angles. Triple the angles, average their unit vectors and divide the resulting direction by three. This removes the three nominal offsets and leaves an estimate of φ modulo 120°. Choose the branch nearest the previous estimate. Assign each reading to the nearest of the three predicted angles. The estimator never reads key values to assign a phase.

This use of the third harmonic estimates a common angle. Trying to distinguish the three labels in that harmonic alone would collapse them. Assignment uses the original angles.

**Why the correct branch holds.** Tripled measurement errors lie in ±48°. All vectors lie in a convex cone of width 96°, so their mean direction stays inside it and its length is at least cos(48°). The unwrapped estimate is within 16° of the true phase. A starting reference of zero is within 18° of the first center, giving at most 34° to the estimated branch. Later estimates differ by at most 16° + 7° + 16° = 39°. Both bounds are below the 60° ambiguity threshold. The residual at the correct offset is at most 32°, also less than 60°.

The code stops on coherence below 0.49, a branch movement above 50°, a residual above 40° or repeated assignments in a round. These guards are sufficient for this test model. They do not detect a consistent cyclic relabeling. A known pilot or other independent reference is needed to certify absolute loop identity. Missing frames, unknown round numbers and unrestricted clock drift are outside the guarantee.

## Exactly 1,000 bytes inside the app

[InnerAI.txt](./InnerAI.txt) is the ASCII model. The same bytes occur once as inert plain text in the HTML. **Checks and limits** includes a **Save InnerAI.txt** button. No second file is needed to run it. Preserve LF line endings and the final newline.

| Part | Bytes | Contents |
| --- | ---: | --- |
| Header, field names, separators and line endings | 72 | Offsets, state count, output cutoff, window, phase guards, initial state, period cap and harmonics |
| Transition data | 928 | 464 bytes written as two hexadecimal digits each |
| Total | **1,000** | ASCII with no BOM |

The host parses the text as data. It supplies the execution rules, trigonometry, event handling and display. The complete app is larger than 1 KB. The C and Java versions store a predecoded copy of the transition data for use on small devices.

- `D` lists offsets. `H` lists the two supported step multipliers. `WIN` is the maximum number of in-flight slots.
- `LOCK` stores minimum coherence as a percentage, maximum branch movement in degrees and maximum slot residual in degrees.
- `P` is the upper period limit. `N` counts candidate states. Initialize three indices to `ZERO`.
- At slot i, forecast 1 when state s is at least `CUT`, otherwise 0. For the actual bit x, load byte number 2s + x of the decoded `HEX` array into the current slot. The next chronological call uses the following slot. A three-element rotating queue removes the need to store an extra clock.

The core needs **three mutable bytes** plus the 464 fixed transition bytes. The C tagged adapter uses 17 mutable bytes in total, comprising three model bytes, twelve buffer bytes and a two-byte position. These figures exclude code, stack, input and output buffers, runtime overhead, measurement recovery and user interface. The browser uses additional memory for analysis, logging and display.

## What the learner can guarantee

**Assumptions.** Each loop independently emits an infinite binary repetition with a fixed period from 1 to 7, starting in any phase. Observations are clean and routed correctly. Each round visits every loop once.

**Result.** Every prediction from beat 37 onward is correct. The 36-beat worst-case learning window and 24-bit deterministic state size are both sharp under these assumptions.

1. **One loop.** Enumerate all 254 binary words of lengths 1 through 7. Repeat each word, take its first 12 bits as history and its thirteenth bit as the answer. Deduplication leaves 232 different histories. The counts by smallest period are 2, 2, 6, 12, 30, 54 and 126.
2. **Why the next bit is unique.** Index the history from 0 to 11. If periods p and q fit and p + q ≤ 12, the predictions at positions 12 − p and 12 − q equal the bit at 12 − p − q by the other period. Equal periods agree trivially. The only other pair is 6 and 7. The positions 6, 0, 7, 1, 8, 2, 9, 3, 10, 4, 11, 5 form a chain of equal bits by those two periods. The two predictions therefore agree. Repeating the argument fixes the infinite continuation.
3. **Encoding.** Complementation pairs the states, so 116 predict zero and 116 predict one. Sort first by answer, then by smallest period, then lexicographically by history. This explains the output threshold of 116. Sorting by history alone would fail.
4. **Update.** Drop the oldest bit of the candidate history and append the observed bit. Choose the legal history with the longest matching suffix. Break ties by smaller period, then by first table index. If the previous state matched the last k real bits, with k < 12, the true new history matches at least k + 1. A periodic stream can be extended backward for these initial histories. After 12 visits the loop has synchronized. All three are ready after 36 beats.
5. **Sharp time.** Repeating `000001` and repeating `0000010` give the same first 11 bits, `00000100000`, and differ at bit 12. Assign either sequence to the last slot and keep the other two identical. The first 35 global bits agree, yet the 36th differs.
6. **Sharp memory.** Independent choices give 232³ = 12,487,168 distinct infinite streams. For any deterministic learner eventually perfect on all of them, fix a common time beyond the last error on every stream. If two streams share a state then, correct feedback forces identical future outputs. Distinct periodic streams cannot share an entire tail. At least 12,487,168 states are necessary. This exceeds 2²³ and fits in 2²⁴. This bound counts all data-dependent memory and assumes that no outside history is available.

The recurrence uses its own previous state to predict what comes next. Supplying real observations is essential for learning. Feeding its guesses back only repeats a hypothesis.

## Reproduce the tests

Run the following inside this folder with Node.js. The first two scripts are independent of any installed packages. The third compares the model bytes across the HTML, text, C and Java versions.

```sh
node verify.cjs
node phase-lock.cjs
node check-model.cjs
```

All results below are synthetic. Each example uses a fresh model, 36 learning beats and 630 scored beats with feedback after each forecast. At h = 1 the three words in D0, D5, D1 order are `10010`, `110100`, `1001101`. Their combined stream has period 630. The noise generator uses seed 163. A random trial flips each clean bit with probability 0.5. The period-8 test uses `00000001` on all loops.

| Correct out of 630 | Three loops | One-byte counter model | Copy lag 3 | Copy lag 21 |
| --- | ---: | ---: | ---: | ---: |
| Clean periods 5, 6, 7 | 630 | 286 | 202 | 406 |
| 10% flip probability | 465 | 315 | 239 | 378 |
| Random trial | 287 | 318 | 320 | 307 |
| Period 8 | 474 | 552 | 474 | 474 |

The one-byte control rotates three signed counters clipped to ±2. A tie predicts zero. It wins the period-8 test. The random trial gives no evidence of a predictive advantage. These individual outcomes do not estimate performance on real users.

- The core checks cover 53,824 combinations of starting state and legal target history in a single loop. No synchronization failures occurred. The three-loop count follows by independence.
- Across 2,000 tagged replays with 1,332,000 events, all predictions and per-loop state updates matched ordered processing. Packet order was shuffled within blocks of 12. The packed JavaScript reference matched the higher-level adapter on another 133,200 events.
- Across 200 hidden-label replays with 133,200 readings, the phase estimate assigned every reading correctly. Maximum measured phase error was about 15.61°. All 126,000 scored predictions were correct on these clean bits. Changing only the anchor to 120° in one replay gave 666 wrong labels and 630 correct predictions.
- Tests use deterministic simulated packets. Reconstructing a tagged stream in arrival order is an offline equivalence check. The live keypad displays a prediction before the user enters the next key.

## Small-device reference

```sh
cc -std=c99 -Wall -Wextra -pedantic check.c -o check
./check
javac InnerAI.java Check.java
java Check
```

The C and Java harnesses use the same fixed 48-bit vector. They are provided for native verification. The JavaScript model and the corresponding byte tables were checked in this release. Native compilation, browser rendering and handset operation remain unverified.

| Check | Vector |
| --- | --- |
| Observations | `111010000111001100011011100010101001010111001110` |
| Forecasts before observing each bit | `000000000000000000000010100010101001010111001110` |
| Final queue, unsigned | `15, 37, 97` |

For the original Nokia 1100, the HTML file needs another device. A possible hardware route is a compatible, authorized development SIM running a small host applet. The [Nokia 1100 user guide, page 54](https://www.manuallib.com/download/pdf12/NOKIA-1100-USER-ACUTE-S-GUIDE.PDF) documents SIM services. [ETSI GSM 11.14, section 6.4.2](https://www.etsi.org/deliver/etsi_ts/101200_101299/101267/08.02.01_60/ts_101267v080201p.pdf) describes GET INKEY. Neither establishes compatibility with this implementation on a particular card or handset.

`InnerAI.java` is a computation class, not an installed applet. On a suitable host, initialize volatile state, show the forecast with a request for a single key, and update only on a valid 0 or 1. Cancellation, timeout and invalid keys must leave the state unchanged. Reboot should reset the session. A first device test would compare all 48 predictions above without network registration, calls, SMS or data transfer.
