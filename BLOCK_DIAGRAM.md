# System Block Diagram

## Magical Bedtime Story Generator - Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                    USER                                      │
│                         (Parent/Child requesting story)                      │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │
                                      │ "A story about a brave turtle 
                                      │  who wants to fly"
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          GENRE/THEME DETECTOR                                │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │ • Analyzes user request                                              │    │
│  │ • Identifies: genre, themes, tone, key elements                      │    │
│  │ • Output: {genre: "adventure", tone: "heartwarming", themes: [...]}  │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          OUTLINE GENERATOR                                   │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │ • Creates structured story outline                                   │    │
│  │ • Defines: title, characters (with traits), setting, 3-act plot     │    │
│  │ • Proposes moral/lesson                                              │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │  USER APPROVAL GATE   │
                          │  ┌─────────────────┐  │
                          │  │ Approve outline │  │◄──── User can modify:
                          │  │ or request      │  │      "Add a sidekick"
                          │  │ changes         │  │      "Make it funnier"
                          │  └─────────────────┘  │
                          └───────────┬───────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          STORY GENERATOR                                     │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │ • Writes full narrative from outline                                 │    │
│  │ • Follows age-appropriate guidelines (5-10 years)                    │    │
│  │ • Maintains character consistency                                    │    │
│  │ • Targets 500-800 words (~5-7 min read)                             │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                       CHARACTER EXTRACTOR                                    │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │ • Analyzes story for character portrayals                            │    │
│  │ • Compares actions/personality to original definitions               │    │
│  │ • Flags any inconsistencies                                          │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                       MULTI-CRITERIA JUDGE                                   │
│                                                                              │
│   ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐         │
│   │ AGE-APPROPRIATE  │  │   VOCABULARY     │  │   ENGAGEMENT     │         │
│   │ No scary/violent │  │ Simple words for │  │ Fun, good pacing │         │
│   │ content (1-10)   │  │ 5-10 yr (1-10)   │  │ hooks (1-10)     │         │
│   └──────────────────┘  └──────────────────┘  └──────────────────┘         │
│                                                                              │
│   ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐         │
│   │ STORY STRUCTURE  │  │ CHARACTER        │  │   MORAL CLARITY  │         │
│   │ Beginning/Middle │  │ CONSISTENCY      │  │ Lesson clear but │         │
│   │ /End (1-10)      │  │ Traits match     │  │ not preachy(1-10)│         │
│   └──────────────────┘  │ actions (1-10)   │  └──────────────────┘         │
│                         └──────────────────┘                                │
│   ┌──────────────────┐                                                      │
│   │ EMOTIONAL WARMTH │    PASS CRITERIA:                                    │
│   │ Heart, good      │    • Overall score ≥ 7                               │
│   │ feelings (1-10)  │    • No individual score < 5                         │
│   └──────────────────┘                                                      │
│                                                                              │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │
                          ┌───────────┴───────────┐
                          │                       │
                    PASS  │                       │  FAIL
                          ▼                       ▼
                    ┌───────────┐          ┌───────────────┐
                    │  Continue │          │ Generate      │
                    │  to User  │          │ Feedback &    │──────┐
                    │  Review   │          │ Suggestions   │      │
                    └─────┬─────┘          └───────────────┘      │
                          │                                        │
                          │                    ┌───────────────────┘
                          │                    │  (Loop back to Story Generator
                          │                    │   up to 3 attempts)
                          │                    ▼
                          │         ┌─────────────────────┐
                          │         │   STORY GENERATOR   │
                          │         │   (with revision    │
                          │         │    instructions)    │
                          │         └─────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                       USER FEEDBACK LOOP                                     │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │ Display story with read time estimate                                │    │
│  │                                                                       │    │
│  │ Options:                                                             │    │
│  │ • [enter] Accept story → Continue to Moral                          │    │
│  │ • [feedback] "Make it funnier" → Regenerate with feedback           │    │
│  │ • [quit] Exit                                                        │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │
                          User satisfied with story
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                       MORAL EXTRACTOR                                        │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │ • Extracts lesson in kid-friendly language                          │    │
│  │ • Provides parent-level explanation                                  │    │
│  │ • Generates discussion questions for family bonding                  │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          FINAL OUTPUT                                        │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │ 📖 Complete Story                                                    │    │
│  │ ⏱️  Read Time Estimate (~5-7 minutes)                                │    │
│  │ 🌟 Moral for Kids                                                    │    │
│  │ 📚 Moral for Parents                                                 │    │
│  │ 💬 Discussion Questions                                              │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Component Summary

| Component | Purpose | LLM Calls |
|-----------|---------|-----------|
| Genre Detector | Categorize story request | 1 |
| Outline Generator | Create structured plan | 1 |
| Story Generator | Write full narrative | 1-4 (with revisions) |
| Character Extractor | Verify character consistency | 1 per story version |
| Multi-Criteria Judge | Quality evaluation | 1 per story version |
| Moral Extractor | Extract lesson & questions | 1 |

## Key Design Decisions

1. **Outline-First Approach**: Generates outline before story, allowing user input early
2. **Multi-Criteria Judging**: 7 dimensions ensure comprehensive quality control
3. **Automatic Revision Loop**: Up to 3 attempts to meet quality threshold
4. **User Feedback Integration**: Users can request changes at multiple points
5. **Character Consistency**: Dedicated analysis prevents character drift
6. **Age-Appropriate Focus**: Multiple checks for content suitable for ages 5-10

## Data Flow

```
User Request
     │
     ▼
Genre Info ─────────────────────────────────────────┐
     │                                               │
     ▼                                               │
Outline ─────────────────────────────────────────┐  │
     │                                            │  │
     ▼                                            │  │
Draft Story ◄─────────────── Revision Feedback   │  │
     │                              ▲             │  │
     ▼                              │             │  │
Character Analysis ─────────────────┼─────────────┘  │
     │                              │                │
     ▼                              │                │
Judge Result ───────────────────────┘                │
     │                                               │
     │ (if pass)                                     │
     ▼                                               │
User Feedback Loop ◄─────────────────────────────────┘
     │
     ▼
Moral Extraction
     │
     ▼
Final Output
```

