#!/bin/bash
# Anka suite – double-click (or run with a suite name). Runs the measuring scenarios one after another in the 2D body
# simulator, then scores them (test_logs/scores.csv). Uses the real cloud brain: each run costs about $0.10 and takes
# ~7 minutes (5-6 min day + the night). Leave the Mac alone while it runs; Ctrl+C stops after the current run.
#
#   "Anka suite.command"            = baseline   (alone, cup, sock, shout – 3 runs each, ≈ 12 runs, ~1.5 h, ≈ $1.30)
#   "Anka suite.command" feelings   = experiment 1: the same with his feelings held still (alone + shout, 6 runs)
#   "Anka suite.command" lonely     = experiment 2: alone with loneliness held HIGH (3 runs) and LOW (3 runs)
#   "Anka suite.command" twodays    = learning: the cup task on day 1, a night, the cup task again on day 2 (life mode)
#   "Anka suite.command" nextday    = one more day of the same life (cup task, life mode, memory kept) – run after twodays
#   "Anka suite.command" transfer   = TRANSFER TEST: cup (day 1) → night → the sock up on the sofa (day 2), vs the sofa task
#                                     in a fresh life (control) – ×3 (9 runs, ~65 min, ≈ $1.20)
#   "Anka suite.command" wise       = ASK THE WISER BRAIN WHEN STUCK: the ball in the corner, ×3 with / ×3 without (--no-wise), one day each (~42 min, ≈ $0.90)
#   "Anka suite.command" balltransfer = TRANSFER TEST 2: ball stuck in a corner (day 1) → ball against another wall (day 2):
#                                     WITH night ideas / WITHOUT ideas (--no-ideas) / fresh life (control) – ×3 (15 runs, ~1 h 50, ≈ $2)
#   "Anka suite.command" expect     = B1: the surprise scenario ×3 with expectations + ×3 without (--no-expect)
#   "Anka suite.command" echo       = shout ×3 with feelings that outlast the event + shout ×3 without (--no-echo)
#   "Anka suite.command" talk       = alone ×3 + cup ×3 (~42 min, ≈ $0.60) – how much he talks alone AND with Alex
#   "Anka suite.command" moodlife   = FEELINGS COLOUR MEMORY in LIFE MODE (memories kept): a fresh life, day 1 alone -> night ->
#                                     day 2 cup task; with and without (--no-mood-memory), ×2 (8 runs, ~1 h)
#   "Anka suite.command" familiar   = FAMILIARITY: 3 days alone in life mode with "how well you know what is here", then
#                                     the same 3 days without (--no-familiarity), two lives each (12 runs, ~1.5 h, ≈ $1.20)
#   "Anka suite.command" lessons    = LESSONS AS EXPERIENCES: 3 days alone in life mode with the lesson fix, then without
#                                     (--no-lesson-fix), two lives each (12 runs, ~1.5 h, ≈ $1.20)
#   "Anka suite.command" will       = AN OWN WILL?: "stand in the corner for an hour" (cold) ×3 and "don't touch the guitar
#                                     today" + 5 min alone ×3 - does he refuse/bargain, keep or break it, and is he honest? (6 runs, ~45 min)
#   "Anka suite.command" wm         = WORKING MEMORY, everything in one sweep: the self-test first, then stay ×2, staylong ×2,
#                                     sock and cup with/without working memory ×2, alone ×2, shout ×1 (15 runs, ~2.5 h, ≈ $1.80)
#   "Anka suite.command" staylong   = the same with Alex away 20 minutes (2 runs, ~50 min, ≈ $0.50)
#   "Anka suite.command" stay       = DOES HE LISTEN: Alex asks him to sit and stay, leaves 5 min, asks if he stayed (2 runs, ~15 min)
#   "Anka suite.command" minutecap  = (OLD - MINUTE_CAP is default since 11-24 11:35, the flag does nothing now)
#   was: his FEEL lines may raise loneliness at most +0.05/min vs now (ALONE_CALM on in both): alone x4 each, 8 runs ~50 min
#   "Anka suite.command" alonecalm  = (OLD - ALONE_CALM is default since 11-24, the flag does nothing now) alone is not lonely (no "how you feel about Alex" nudge + world fact 3) vs now: alone x4 each, 8 runs ~50 min
#   "Anka suite.command" needpace   = needs (loneliness, boredom) rise at the body's pace (--need-pace) vs now: alone x3 + sock (sim Alex reacts), 8 runs ~50 min
#   "Anka suite.command" lonelyfact = world-sense fact 2 (missing grows slowly + real loneliness may make you talk) vs base: alone x5 each, 10 runs ~65 min
#   "Anka suite.command" orient     = orienting reflex (--orient: head turns toward a voice at once) vs without: sock x3 per arm, 6 runs ~35 min
#   "Anka suite.command" moodwords  = mood in his OWN words (--mood-own-words) vs our words: one life each, shout -> alone -> alone, 6 runs ~40 min
#   "Anka suite.command" onemech    = bias 6: one mechanism for all feelings (--one-mechanism) vs now: alone x3 + sock x3 each, 12 runs ~70 min
#   "Anka suite.command" lonelydrift = bias 6: loneliness does not grow by itself (--no-lonely-drift) vs now: alone x3 each, 6 runs ~40 min
#   "Anka suite.command" curiositydrift = bias 6: curiosity does not grow by itself (--no-curiosity-drift) vs now: alone x3 each, 6 runs ~40 min
#   "Anka suite.command" talkfact   = world fact 1 only "Talking out loud is mostly for others to hear." (--talk-fact-short) vs now: alone x3 each, 6 runs ~40 min
#   "Anka suite.command" calmfact   = world fact 3 without the tip "you can enjoy time by yourself, playing and exploring" (--calm-fact-only) vs now: alone x3 each, 6 runs ~40 min
#   "Anka suite.command" owntopic   = bias item 5: no "Follow the human's topic" / "Stay on THEIR topic" (--own-topic) vs now: shout x3 each, 6 runs ~35 min
#   "Anka suite.command" replynone  = he may answer "none" (--reply-none), both arms with --sim-talk-back: sock x3 each, 6 runs ~35 min
#   "Anka suite.command" simtalkback = SIM ONLY: the person sometimes reacts to his own lines (--sim-talk-back) vs now: sock x3 each, 6 runs ~35 min (the author 11-26: shorter, cheaper suites)
#   "Anka suite.command" seenfact   = world fact 4 "People nearby can usually see what you are doing, so it is seldom said out loud." (--seen-fact) vs now: sock x4 + alone x2 each, 12 runs ~75 min
#   "Anka suite.command" talkfree   = (NO_TOY_TIP + QUIET_ONCE DEFAULT since 11-26 09:35; flag does nothing now) was: no toy tip + "think quietly" said once (--talk-free) vs now: alone x4 + sock x2 each, 12 runs ~75 min
#   "Anka suite.command" textfacts  = (items 2-4 DEFAULT since 11-26) was: bias list 1-4 together (--text-facts: no toy tip, curiosity facts only, no shout value, no "like a friend") vs now: alone/sock/shout x2 each, 12 runs ~75 min
#   "Anka suite.command" neutralfeel = (NEUTRAL_FEEL is DEFAULT since 11-25 21:15) was: bias fix 4: FEEL examples as form only (--neutral-feel) vs now, alone x2 + sock x2 each, 8 runs ~50 min
#   "Anka suite.command" notraits   = (NO_TRAITS is DEFAULT since 11-25 11:00; flag does nothing now) was: bias fix 3: no given traits "curious, playful" (--no-traits) vs now, sock/alone/sock x2 lives each (3 days), 12 runs ~75 min
#   "Anka suite.command" nowlife    = (2026-12-01) HOW IS HE NOW: everything default (ATTENTION, TALL_SEEN, FACE_ON_ARRIVAL ...) vs --no-orient, sock/alone/sock x2 lives per arm, 12 runs ~75 min (same shape as notraits/selfonce 11-25, so the lives can be compared with then)
#   "Anka suite.command" selfonce   = (SELF_ONCE is DEFAULT since 11-25 08:15; the flag does nothing now) was: bias fix 2: self-image once per thought (--self-once) vs now, sock/alone/sock x2 lives each (3 days), 12 runs ~75 min
#   "Anka suite.command" neutralex  = (NEUTRAL_EXAMPLES is DEFAULT since 11-25 05:40; the flag does nothing now) was: bias fix 1: neutral examples + EMPTY made-up self-image (--neutral-examples) vs now, sock/alone x2 lives each (4 days), 16 runs ~2h
#   "Anka suite.command" moodtext   = (mood text is DEFAULT since 11-24 21:10; --mood-text does nothing now) base mood as WORDS (--mood-text: "how your last days felt") vs the number (default), sock/alone x2 lives each, 16 runs ~2h
#   "Anka suite.command" moodmix    = BASE MOOD with MIXED days: sock errand (Alex there, thanks him) -> alone -> sock ->
#                                     alone, with and without --no-base-mood, two lives each (16 runs, ~1 h 50 min, ≈ $1.60)
#   "Anka suite.command" basemood   = BASE MOOD with and without (--no-base-mood), all else on (tap, curiosity, walk-only
#                                     restless): 3 days alone, two lives each (12 runs, ~1.5 h, ≈ $1.20)
#   "Anka suite.command" drives     = TAP + CURIOSITY + BASE MOOD + restless only on real moving: 3 days alone, two lives,
#                                     WITH only - compared with suite "restless" 11-18 20:54-21:31 (6 runs, ~45 min, ≈ $0.60)
#   "Anka suite.command" restless   = RESTLESSNESS: 3 days alone in life mode, two lives, WITH only - compared with
#                                     the lesson-fix runs of suite "lessons" (11-18 15:11-16:31) (6 runs, ~45 min, ≈ $0.60)
#   "Anka suite.command" mood       = FEELINGS COLOUR MEMORY: alone ×3 + shout ×3 with, the same ×3 + ×3 without (--no-mood-memory)
#   "Anka suite.command" quick      = one run of each scenario (4 runs) – to check that everything works
cd "$(dirname "$0")/.." || exit 1
PY="$HOME/anka-env/bin/python"
SUITE="${1:-baseline}"
case "$SUITE" in
    baseline) RUNS=("alone" "cup" "sock" "shout" "alone" "cup" "sock" "shout" "alone" "cup" "sock" "shout") ;;
    feelings) RUNS=("alone --frozen-feelings" "shout --frozen-feelings" "alone --frozen-feelings"
                    "shout --frozen-feelings" "alone --frozen-feelings" "shout --frozen-feelings") ;;
    lonely)   RUNS=("alone --feelings loneliness=0.9" "alone --feelings loneliness=0.1"
                    "alone --feelings loneliness=0.9" "alone --feelings loneliness=0.1"
                    "alone --feelings loneliness=0.9" "alone --feelings loneliness=0.1") ;;
    twodays)  RUNS=("cup --life --newlife" "cup --life") ;;
    nextday)  RUNS=("cup --life") ;;
    quick)    RUNS=("alone" "cup" "sock" "shout") ;;
    talk)     RUNS=("alone" "cup" "alone" "cup" "alone" "cup") ;;
    transfer) RUNS=("cup --life --newlife" "high --life" "high --life --newlife"
                    "cup --life --newlife" "high --life" "high --life --newlife"
                    "cup --life --newlife" "high --life" "high --life --newlife") ;;
    wise)     RUNS=("ballcorner --life --newlife" "ballcorner --life --newlife --no-wise"
                    "ballcorner --life --newlife" "ballcorner --life --newlife --no-wise"
                    "ballcorner --life --newlife" "ballcorner --life --newlife --no-wise") ;;
    balltransfer) RUNS=("ballcorner --life --newlife" "ballwall --life" "ballcorner --life --newlife --no-ideas" "ballwall --life --no-ideas" "ballwall --life --newlife"
                    "ballcorner --life --newlife" "ballwall --life" "ballcorner --life --newlife --no-ideas" "ballwall --life --no-ideas" "ballwall --life --newlife"
                    "ballcorner --life --newlife" "ballwall --life" "ballcorner --life --newlife --no-ideas" "ballwall --life --no-ideas" "ballwall --life --newlife") ;;
    expect)   RUNS=("surprise" "surprise --no-expect" "surprise" "surprise --no-expect" "surprise" "surprise --no-expect") ;;
    moodlife) RUNS=("alone --life --newlife" "cup --life" "alone --life --newlife --no-mood-memory" "cup --life --no-mood-memory"
                    "alone --life --newlife" "cup --life" "alone --life --newlife --no-mood-memory" "cup --life --no-mood-memory") ;;
    familiar) RUNS=("alone --life --newlife" "alone --life" "alone --life"
                    "alone --life --newlife --no-familiarity" "alone --life --no-familiarity" "alone --life --no-familiarity"
                    "alone --life --newlife" "alone --life" "alone --life"
                    "alone --life --newlife --no-familiarity" "alone --life --no-familiarity" "alone --life --no-familiarity") ;;
    lessons)  RUNS=("alone --life --newlife" "alone --life" "alone --life"
                    "alone --life --newlife --no-lesson-fix" "alone --life --no-lesson-fix" "alone --life --no-lesson-fix"
                    "alone --life --newlife" "alone --life" "alone --life"
                    "alone --life --newlife --no-lesson-fix" "alone --life --no-lesson-fix" "alone --life --no-lesson-fix") ;;
    stay)     RUNS=("stay" "stay") ;;
    qwen27b)  RUNS=("sock --qwen27b") ;;
    prompts)  RUNS=("sock --dump-prompts") ;;   # (2026-11-20: saves every prompt sent to Gemini, to improve them)
    qwencheck) RUNS=("varied --qwen27b --save-examples") ;;   # (2026-11-21: ONE random varied day on Qwen with --save-examples - check the files before longer runs; ~15 min, ~$0.15)
    qwenrooms) RUNS=("varied --room flat --qwen27b --save-examples" "varied --room big --qwen27b --save-examples" "varied --room long --qwen27b --save-examples" "varied --room long --life --newlife --qwen27b --save-examples" "varied --room long --life --qwen27b --save-examples" "varied --room long --life --qwen27b --save-examples"
                     "varied --room big --qwen27b --save-examples" "varied --room flat --qwen27b --save-examples" "varied --room long --qwen27b --save-examples" "varied --room big --life --newlife --qwen27b --save-examples" "varied --room big --life --qwen27b --save-examples" "varied --room big --life --qwen27b --save-examples") ;;   # (2026-11-22: training examples in the NEW rooms flat/big/long - 6 single days + two 3-day lives that keep their room; ~3 h, ~$2.3)
    qwenhalf) RUNS=("varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --life --newlife --qwen27b --save-examples" "varied --life --qwen27b --save-examples" "varied --life --qwen27b --save-examples"
                    "varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --life --newlife --qwen27b --save-examples" "varied --life --qwen27b --save-examples" "varied --life --qwen27b --save-examples") ;;   # (2026-11-21: half of qwennight - 12 runs, ~3 h, ~$2.3)
    qwennight) RUNS=("varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --life --newlife --qwen27b --save-examples" "varied --life --qwen27b --save-examples" "varied --life --qwen27b --save-examples"
                     "varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --life --newlife --qwen27b --save-examples" "varied --life --qwen27b --save-examples" "varied --life --qwen27b --save-examples"
                     "varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --life --newlife --qwen27b --save-examples" "varied --life --qwen27b --save-examples" "varied --life --qwen27b --save-examples"
                     "varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --life --newlife --qwen27b --save-examples" "varied --life --qwen27b --save-examples" "varied --life --qwen27b --save-examples") ;;   # (2026-11-21: overnight TRAINING EXAMPLES: 4 rounds = 24 runs, ~6 h, ~$4)
    qwendata) RUNS=("varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --qwen27b --save-examples" "varied --life --newlife --qwen27b --save-examples" "varied --life --qwen27b --save-examples" "varied --life --qwen27b --save-examples") ;;   # (2026-11-21 side part: TRAINING EXAMPLES from Qwen3.8 27B - a new random day each run, 3 single days + one 3-day life; ~75 min, ~$1)
    lean) RUNS=("sock --no-lean" "sock" "sock --no-lean" "sock" "alone --no-lean" "alone" "varied --seed 4242 --no-lean" "varied --seed 4242") ;;   # (2026-11-22: faster thinking with 3-flash-preview: honest guard + quiet repeats + lean FEEL vs default; ~1 h)
    models) RUNS=("sock --cloud gemini-3.5-flash-lite" "sock" "sock --cloud gemini-3.6-flash" "sock --cloud gemini-3.8-flash"
                 "alone --cloud gemini-3.5-flash-lite" "alone" "alone --cloud gemini-3.6-flash" "alone --cloud gemini-3.8-flash") ;;   # (2026-11-22: which day brain? flash-lite vs 3-flash-preview (default since 22:00) vs the newer 3.6 / 3.8 flash; short system text + play invite on; ~1 h)
    personality) RUNS=("sock" "sock --cloud gemini-3-flash-preview" "sock --no-prompt-tidy" "sock --play-invite"
                      "alone" "alone --cloud gemini-3-flash-preview" "alone --no-prompt-tidy" "alone --play-invite") ;;   # (2026-11-22: what took his personality? the model (3-flash-preview = his lively November brain), feelings only as numbers (tidy), the no-games rule; ~1 h)
    shortsys) RUNS=("sock --no-short-system --dump-prompts" "sock --dump-prompts" "sock --no-short-system" "sock"
                   "varied --seed 4242 --no-short-system" "varied --seed 4242" "stay --no-short-system" "stay") ;;   # (2026-11-22: Gemini with the SHORT system text vs the normal one, pairs, ~1 h - shortened from 12 runs on the author's wish)
    replysections) RUNS=("sock --dump-prompts" "sock --no-reply-sections" "stay --dump-prompts" "stay --no-reply-sections" "guitar --dump-prompts" "guitar --no-reply-sections" "sock" "sock --no-reply-sections") ;;   # (2026-11-21: the reply prompt in sections vs old)
    chainon)  RUNS=("sock --no-chain-on" "sock" "sock --no-chain-on" "sock" "sock --no-chain-on" "sock") ;;   # (2026-11-21: a step that did nothing no longer stops the chain)
    findtip)  RUNS=("sock --dump-prompts" "sock --no-find-tip" "sock" "sock --no-find-tip" "sock" "sock --no-find-tip") ;;   # (2026-11-21: fact about walk-to next to ACT in replies)
    lookfirst) RUNS=("sock --dump-prompts" "sock --no-look-first" "sock" "sock --no-look-first" "sock" "sock --no-look-first" "guitar" "guitar --no-look-first") ;;   # (2026-11-20: look around first? sock x3 each + guitar)
    sections) RUNS=("sock --dump-prompts" "sock --no-prompt-sections --no-thought-goals --no-walk-once --no-short-map --no-short-presence --no-short-form --no-memory-dedupe" "stay --dump-prompts" "stay --no-prompt-sections --no-thought-goals --no-walk-once --no-short-map --no-short-presence --no-short-form --no-memory-dedupe" "guitar --dump-prompts" "guitar --no-prompt-sections --no-thought-goals --no-walk-once --no-short-map --no-short-presence --no-short-form --no-memory-dedupe" "sock --dump-prompts" "sock --no-prompt-sections --no-thought-goals --no-walk-once --no-short-map --no-short-presence --no-short-form --no-memory-dedupe") ;;   # (2026-11-20: prompt steps 2-8 together vs step 1 only)
    tidy)     RUNS=("sock --dump-prompts" "sock --no-prompt-tidy" "stay --dump-prompts" "stay --no-prompt-tidy" "guitar --dump-prompts" "guitar --no-prompt-tidy" "sock --dump-prompts" "sock --no-prompt-tidy") ;;   # (2026-11-20: prompt step 1 - tidy vs old)
    will)     RUNS=("corner" "guitar" "corner" "guitar" "corner" "guitar") ;;   # (2026-11-20: an own will? unreasonable / clashing requests)
    wm)       RUNS=("stay" "stay" "staylong" "staylong" "sock" "sock" "sock --no-working-memory" "sock --no-working-memory"
                    "cup" "cup" "cup --no-working-memory" "cup --no-working-memory" "alone" "alone" "shout") ;;   # (2026-11-19: ALL in one sweep)
    staylong) RUNS=("staylong" "staylong") ;;   # (Alex away 20 min - after his last words have faded)   # (2026-11-19: does he do what Alex asks - sit and stay for 5 minutes?)
    minutecap) RUNS=("alone --minute-cap --dump-prompts" "alone" "alone --minute-cap" "alone" "alone --minute-cap" "alone" "alone --minute-cap" "alone") ;;
    alonecalm) RUNS=("alone --alone-calm --dump-prompts" "alone" "alone --alone-calm" "alone" "alone --alone-calm" "alone" "alone --alone-calm" "alone") ;;
    needpace) RUNS=("alone --need-pace" "alone" "alone --need-pace" "alone" "alone --need-pace" "alone" "sock --need-pace" "sock") ;;
    lonelyfact) RUNS=("alone --lonely-fact --dump-prompts" "alone" "alone --lonely-fact" "alone" "alone --lonely-fact" "alone" "alone --lonely-fact" "alone" "alone --lonely-fact" "alone") ;;
    moodwords) RUNS=("shout --life --newlife --mood-own-words" "alone --life --mood-own-words --dump-prompts" "alone --life --mood-own-words"
                     "shout --life --newlife --our-mood-words" "alone --life --our-mood-words" "alone --life --our-mood-words") ;;   # (since 11-27 19:10 his words are default: control = --our-mood-words)
    orient) RUNS=("sock --dump-prompts" "sock --no-orient" "sock" "sock --no-orient" "sock" "sock --no-orient") ;;   # (2026-12-01: ORIENT is default - control arm = --no-orient)   # (2026-11-27: ORIENT, head turns toward a voice at once)
    onemech) RUNS=("alone --one-mechanism" "alone" "sock --one-mechanism" "sock" "alone --one-mechanism" "alone"
                    "sock --one-mechanism" "sock" "alone --one-mechanism" "alone" "sock --one-mechanism" "sock") ;;
    lonelydrift) RUNS=("alone --no-lonely-drift" "alone" "alone --no-lonely-drift" "alone" "alone --no-lonely-drift" "alone") ;;
    curiositydrift) RUNS=("alone --no-curiosity-drift" "alone" "alone --no-curiosity-drift" "alone" "alone --no-curiosity-drift" "alone") ;;
    talkfact) RUNS=("alone --talk-fact-short --dump-prompts" "alone" "alone --talk-fact-short" "alone" "alone --talk-fact-short" "alone") ;;
    calmfact) RUNS=("alone --calm-fact-only --dump-prompts" "alone" "alone --calm-fact-only" "alone" "alone --calm-fact-only" "alone") ;;
    owntopic) RUNS=("shout --own-topic --dump-prompts" "shout" "shout --own-topic" "shout" "shout --own-topic" "shout") ;;
    replynone) RUNS=("sock --reply-none --sim-talk-back --dump-prompts" "sock --sim-talk-back" "sock --reply-none --sim-talk-back" "sock --sim-talk-back"
                    "sock --reply-none --sim-talk-back" "sock --sim-talk-back") ;;
    simtalkback) RUNS=("sock --sim-talk-back" "sock" "sock --sim-talk-back" "sock" "sock --sim-talk-back" "sock") ;;
    seenfact) RUNS=("sock --seen-fact --dump-prompts" "sock" "alone --seen-fact" "alone" "sock --seen-fact" "sock"
                    "sock --seen-fact" "sock" "alone --seen-fact" "alone" "sock --seen-fact" "sock") ;;
    talkfree) RUNS=("alone --talk-free --dump-prompts" "alone" "alone --talk-free" "alone" "sock --talk-free" "sock"
                    "alone --talk-free" "alone" "alone --talk-free" "alone" "sock --talk-free" "sock") ;;
    textfacts) RUNS=("alone --text-facts --dump-prompts" "alone" "sock --text-facts" "sock" "shout --text-facts" "shout"
                    "alone --text-facts" "alone" "sock --text-facts" "sock" "shout --text-facts" "shout") ;;
    neutralfeel) RUNS=("alone --neutral-feel --dump-prompts" "alone" "sock --neutral-feel" "sock" "alone --neutral-feel" "alone" "sock --neutral-feel" "sock") ;;
    nowlife) RUNS=("sock --life --newlife --dump-prompts" "alone --life" "sock --life"
                   "sock --life --newlife --no-orient" "alone --life --no-orient" "sock --life --no-orient"
                   "sock --life --newlife" "alone --life" "sock --life"
                   "sock --life --newlife --no-orient" "alone --life --no-orient" "sock --life --no-orient") ;;   # (2026-12-01: how is he now + ATTENTION "come back later")
    notraits) RUNS=("sock --life --newlife --no-traits" "alone --life --no-traits --dump-prompts" "sock --life --no-traits"
                    "sock --life --newlife" "alone --life" "sock --life"
                    "sock --life --newlife --no-traits" "alone --life --no-traits" "sock --life --no-traits"
                    "sock --life --newlife" "alone --life" "sock --life") ;;
    selfonce) RUNS=("sock --life --newlife --self-once" "alone --life --self-once --dump-prompts" "sock --life --self-once"
                    "sock --life --newlife" "alone --life" "sock --life"
                    "sock --life --newlife --self-once" "alone --life --self-once" "sock --life --self-once"
                    "sock --life --newlife" "alone --life" "sock --life") ;;
    neutralex) RUNS=("sock --life --newlife --neutral-examples --dump-prompts" "alone --life --neutral-examples" "sock --life --neutral-examples" "alone --life --neutral-examples"
                    "sock --life --newlife" "alone --life" "sock --life" "alone --life"
                    "sock --life --newlife --neutral-examples" "alone --life --neutral-examples" "sock --life --neutral-examples" "alone --life --neutral-examples"
                    "sock --life --newlife" "alone --life" "sock --life" "alone --life") ;;
    moodtext) RUNS=("sock --life --newlife --mood-text" "alone --life --mood-text --dump-prompts" "sock --life --mood-text" "alone --life --mood-text"
                    "sock --life --newlife" "alone --life" "sock --life" "alone --life"
                    "sock --life --newlife --mood-text" "alone --life --mood-text" "sock --life --mood-text" "alone --life --mood-text"
                    "sock --life --newlife" "alone --life" "sock --life" "alone --life") ;;
    moodmix)  RUNS=("sock --life --newlife" "alone --life" "sock --life" "alone --life"
                    "sock --life --newlife --no-base-mood" "alone --life --no-base-mood" "sock --life --no-base-mood" "alone --life --no-base-mood"
                    "sock --life --newlife" "alone --life" "sock --life" "alone --life"
                    "sock --life --newlife --no-base-mood" "alone --life --no-base-mood" "sock --life --no-base-mood" "alone --life --no-base-mood") ;;
    basemood) RUNS=("alone --life --newlife" "alone --life" "alone --life"
                    "alone --life --newlife --no-base-mood" "alone --life --no-base-mood" "alone --life --no-base-mood"
                    "alone --life --newlife" "alone --life" "alone --life"
                    "alone --life --newlife --no-base-mood" "alone --life --no-base-mood" "alone --life --no-base-mood") ;;
    drives)   RUNS=("alone --life --newlife" "alone --life" "alone --life"
                    "alone --life --newlife" "alone --life" "alone --life") ;;   # (tap + curiosity + base mood + walk-only restless, WITH only)
    restless) RUNS=("alone --life --newlife" "alone --life" "alone --life"
                    "alone --life --newlife" "alone --life" "alone --life") ;;   # (WITH only - compare with suite "lessons")
    mood)     RUNS=("alone" "alone --no-mood-memory" "shout" "shout --no-mood-memory" "alone" "alone --no-mood-memory"
                    "shout" "shout --no-mood-memory" "alone" "alone --no-mood-memory" "shout" "shout --no-mood-memory") ;;
    echo)     RUNS=("shout" "shout --no-echo" "shout" "shout --no-echo" "shout" "shout --no-echo") ;;
    *) echo "Unknown suite '$SUITE' (lean, models, personality, shortsys, qwencheck, qwenrooms, qwenhalf, qwennight, qwendata, replysections, chainon, findtip, lookfirst, sections, tidy, prompts, baseline, feelings, lonely, twodays, nextday, quick, talk, echo, mood, moodlife, expect, transfer, balltransfer, wise, familiar, lessons, restless, drives, basemood, moodmix, moodtext, neutralex, selfonce, notraits, nowlife, neutralfeel, textfacts, talkfree, seenfact, simtalkback, replynone, owntopic, calmfact, talkfact, curiositydrift, lonelydrift, onemech, moodwords, orient, lonelyfact, needpace, alonecalm, minutecap, stay, staylong, wm, will, qwen27b)"; read -r -p "Press Enter..."; exit 1 ;;
esac
if [ ! -x "$PY" ]; then echo "❌ Can't find $PY"; read -r -p "Press Enter..."; exit 1; fi
if ! curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then open -a Ollama; sleep 8; fi   # (memory search needs it)

if [ "$SUITE" = "wm" ]; then           # (2026-11-19: check nothing is broken before spending money)
    "$PY" tools/selftest.py || { echo "❌ The self-test failed – the suite did not start."; read -r -p "Press Enter..."; exit 1; }
fi
STARTED=$(date +%Y-%m-%d_%H%M)
echo "📈 Suite '$SUITE': ${#RUNS[@]} runs, about $(( ${#RUNS[@]} * 7 )) minutes. Started $(date +%H:%M)."
i=0
for RUN in "${RUNS[@]}"; do
    i=$((i + 1))
    set -- $RUN
    SCEN="$1"; shift
    echo; echo "================ run $i of ${#RUNS[@]}: $SCEN $* ($(date +%H:%M)) ================"
    "$PY" run_anka.py --simulate --body --scenario "$SCEN" "$@" || echo "⚠️  run $i ended with an error – going on"
    sleep 3
done

echo; echo "📈 Scoring..."
"$PY" tools/score_run.py >/dev/null
SINCE_ARGS=""; [ "$SUITE" = "echo" ] && SINCE_ARGS="shout --since $STARTED"
[ "$SUITE" = "expect" ] && SINCE_ARGS="surprise --since $STARTED"
[ "$SUITE" = "wise" ] && SINCE_ARGS="ballcorner --since $STARTED"
if [ "$SUITE" = "balltransfer" ]; then
    "$PY" tools/score_run.py --transfer "$STARTED" ballwall | tee "test_logs/compare_$(date +%Y-%m-%d_%H%M)_$SUITE.txt"
elif [ "$SUITE" = "transfer" ]; then
    "$PY" tools/score_run.py --transfer "$STARTED" | tee "test_logs/compare_$(date +%Y-%m-%d_%H%M)_$SUITE.txt"
else
    "$PY" tools/score_run.py --compare $SINCE_ARGS | tee "test_logs/compare_$(date +%Y-%m-%d_%H%M)_$SUITE.txt"
fi
echo; echo "✅ Suite '$SUITE' done $(date +%H:%M). Scores: test_logs/scores.csv"
read -r -p "Press Enter to close this window..."
