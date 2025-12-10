import os
from openai import OpenAI
import json
import re

"""
Before submitting the assignment, describe here in a few sentences what you would have built next if you spent 2 more hours on this project:

1. Add voice narration using text-to-speech API for a true "bedtime story" experience
2. Implement story saving/loading so kids can continue stories across sessions
3. Add illustration prompts that could be fed to DALL-E for picture book pages
4. Create a "story memory" system that remembers past stories and can reference them
5. Add multiple narrator personality options (gentle grandma, excited adventurer, etc.)
"""

# ============================================================================
# CORE MODEL CALL
# ============================================================================

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def call_model(prompt: str, max_tokens=3000, temperature=0.1) -> str:
    """Call the OpenAI model with the given prompt."""
    resp = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        stream=False,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return resp.choices[0].message.content


def call_model_json(prompt: str, max_tokens=2000, temperature=0.1) -> dict:
    """Call model and parse JSON response."""
    response = call_model(prompt, max_tokens, temperature)
    # Try to extract JSON from the response
    try:
        # Look for JSON in code blocks first
        json_match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', response)
        if json_match:
            return json.loads(json_match.group(1))
        # Try parsing the whole response
        return json.loads(response)
    except json.JSONDecodeError:
        # Try to find JSON-like content
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            try:
                return json.loads(json_match.group())
            except:
                pass
        return {"error": "Could not parse JSON", "raw": response}


# ============================================================================
# GENRE/THEME DETECTION
# ============================================================================

def detect_genre(user_request: str) -> dict:
    """Detect the genre and themes from user's story request."""
    prompt = f"""Analyze this bedtime story request and categorize it.

Request: "{user_request}"

Respond in JSON format:
{{
    "genre": "one of: adventure, fairy_tale, animal_story, fantasy, friendship, funny, mystery, educational",
    "themes": ["list", "of", "themes"],
    "main_elements": ["key", "story", "elements", "mentioned"],
    "suggested_tone": "gentle/exciting/humorous/magical/heartwarming"
}}

Only respond with the JSON, no other text."""

    return call_model_json(prompt, temperature=0.3)


# ============================================================================
# OUTLINE GENERATION
# ============================================================================

def generate_outline(user_request: str, genre_info: dict) -> dict:
    """Generate a story outline for user approval."""
    prompt = f"""Create a story outline for a bedtime story for children ages 5-10.

Story Request: "{user_request}"
Genre: {genre_info.get('genre', 'adventure')}
Tone: {genre_info.get('suggested_tone', 'heartwarming')}
Themes: {', '.join(genre_info.get('themes', ['friendship']))}

Create an outline with:
1. A catchy title
2. Main characters (2-4 characters with brief descriptions)
3. Setting description
4. Three-act structure (Beginning, Middle, End - 2-3 sentences each)
5. The moral/lesson of the story

Respond in JSON format:
{{
    "title": "Story Title",
    "characters": [
        {{"name": "Character Name", "description": "Brief description", "traits": ["trait1", "trait2"]}}
    ],
    "setting": "Description of where/when the story takes place",
    "plot": {{
        "beginning": "Setup - introduce characters and situation",
        "middle": "Conflict/Adventure - the main challenge or journey",
        "end": "Resolution - how everything works out"
    }},
    "moral": "The lesson children will learn"
}}

Only respond with the JSON."""

    return call_model_json(prompt, temperature=0.7)


# ============================================================================
# STORY GENERATION
# ============================================================================

def generate_story(outline: dict, genre_info: dict, revision_feedback: str = None) -> str:
    """Generate the full story based on the approved outline."""
    
    revision_instruction = ""
    if revision_feedback:
        revision_instruction = f"""
IMPORTANT REVISION INSTRUCTIONS:
The previous version needs these changes: {revision_feedback}
Make sure to address ALL of these points in the new version.
"""

    prompt = f"""Write a bedtime story for children ages 5-10 based on this outline.

TITLE: {outline.get('title', 'Untitled')}

CHARACTERS:
{json.dumps(outline.get('characters', []), indent=2)}

SETTING: {outline.get('setting', '')}

PLOT:
- Beginning: {outline.get('plot', {}).get('beginning', '')}
- Middle: {outline.get('plot', {}).get('middle', '')}
- End: {outline.get('plot', {}).get('end', '')}

MORAL: {outline.get('moral', '')}

GENRE/TONE: {genre_info.get('genre', 'adventure')} / {genre_info.get('suggested_tone', 'heartwarming')}
{revision_instruction}

WRITING GUIDELINES:
1. Use simple vocabulary appropriate for ages 5-10
2. Keep sentences short and clear
3. Include dialogue to make it engaging
4. Add sensory details (sights, sounds, feelings)
5. Make the characters' emotions relatable
6. Build to an exciting or heartwarming climax
7. End with the moral naturally woven into the resolution
8. Aim for about 500-800 words (5-7 minute read time)
9. NO scary, violent, or inappropriate content
10. Keep character personalities consistent throughout

Write the story now. Start with the title, then tell the story in a warm, engaging narrative voice."""

    return call_model(prompt, max_tokens=2500, temperature=0.8)


# ============================================================================
# CHARACTER EXTRACTION & CONSISTENCY
# ============================================================================

def extract_characters(story: str, original_characters: list) -> dict:
    """Extract character information from the story for consistency checking."""
    prompt = f"""Analyze this story and extract how each character is portrayed.

STORY:
{story}

ORIGINAL CHARACTER DEFINITIONS:
{json.dumps(original_characters, indent=2)}

For each character, identify:
1. Their actions in the story
2. Their personality as shown (not told)
3. Any inconsistencies with their original definition

Respond in JSON:
{{
    "characters": [
        {{
            "name": "Character Name",
            "actions": ["action1", "action2"],
            "shown_personality": ["trait1", "trait2"],
            "consistent_with_definition": true/false,
            "inconsistencies": ["any inconsistencies found"] or []
        }}
    ],
    "overall_consistency_score": 1-10
}}

Only respond with JSON."""

    return call_model_json(prompt, temperature=0.2)


# ============================================================================
# MULTI-CRITERIA JUDGE
# ============================================================================

def judge_story(story: str, outline: dict, character_analysis: dict) -> dict:
    """Multi-criteria evaluation of the story."""
    prompt = f"""You are a children's story quality judge. Evaluate this bedtime story for ages 5-10.

STORY:
{story}

INTENDED MORAL: {outline.get('moral', 'Not specified')}

CHARACTER CONSISTENCY REPORT:
{json.dumps(character_analysis, indent=2)}

Evaluate on these criteria (score 1-10 each):

1. AGE_APPROPRIATENESS: Is it suitable for ages 5-10? No scary/violent/complex content?
2. VOCABULARY: Are words simple enough? Would a 6-year-old understand?
3. ENGAGEMENT: Is it fun, interesting, with good pacing?
4. STORY_STRUCTURE: Clear beginning, middle, end? Good flow?
5. CHARACTER_CONSISTENCY: Do characters behave consistently with their defined traits?
6. MORAL_CLARITY: Is the lesson clear but not preachy?
7. EMOTIONAL_WARMTH: Does it have heart? Will kids feel good?
8. CREATIVITY: Is the story original and imaginative? Does it avoid cliches and generic tropes? Are there unexpected or delightful elements that surprise the reader?

Respond in JSON:
{{
    "scores": {{
        "age_appropriateness": {{"score": 1-10, "reason": "brief explanation"}},
        "vocabulary": {{"score": 1-10, "reason": "brief explanation"}},
        "engagement": {{"score": 1-10, "reason": "brief explanation"}},
        "story_structure": {{"score": 1-10, "reason": "brief explanation"}},
        "character_consistency": {{"score": 1-10, "reason": "brief explanation"}},
        "moral_clarity": {{"score": 1-10, "reason": "brief explanation"}},
        "emotional_warmth": {{"score": 1-10, "reason": "brief explanation"}},
        "creativity": {{"score": 1-10, "reason": "brief explanation"}}
    }},
    "overall_score": 1-10,
    "pass": true/false (true if overall >= 7 and no individual score below 5),
    "critical_issues": ["list any major problems that must be fixed"],
    "suggestions": ["list of improvements if not passing"]
}}

Only respond with JSON."""

    return call_model_json(prompt, temperature=0.2)


# ============================================================================
# MORAL EXTRACTION
# ============================================================================

def extract_moral(story: str) -> dict:
    """Extract and articulate the moral of the story."""
    prompt = f"""Read this children's story and extract its moral/lesson.

STORY:
{story}

Provide:
1. The main moral in one simple sentence a child would understand
2. A slightly more detailed explanation for parents
3. Discussion questions parents can ask kids after reading

Respond in JSON:
{{
    "moral_for_kids": "Simple one-sentence moral",
    "moral_for_parents": "More detailed explanation of the lesson",
    "discussion_questions": [
        "Question 1?",
        "Question 2?",
        "Question 3?"
    ]
}}

Only respond with JSON."""

    return call_model_json(prompt, temperature=0.3)


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def calculate_read_time(story: str) -> dict:
    """Calculate estimated read-aloud time."""
    words = len(story.split())
    # Average read-aloud pace for children's stories: ~150 words/minute
    minutes = words / 150
    return {
        "word_count": words,
        "estimated_minutes": round(minutes, 1),
        "read_time_display": f"~{int(round(minutes))} minute read" if minutes >= 1 else "< 1 minute read"
    }


def print_divider(title: str = ""):
    """Print a visual divider."""
    if title:
        print(f"\n{'='*20} {title} {'='*20}\n")
    else:
        print(f"\n{'='*50}\n")


def print_judge_results(judge_result: dict):
    """Pretty print the judge results."""
    print_divider("STORY QUALITY REPORT")
    
    scores = judge_result.get('scores', {})
    for criteria, data in scores.items():
        score = data.get('score', 0)
        bar = '█' * score + '░' * (10 - score)
        print(f"  {criteria.replace('_', ' ').title():.<25} [{bar}] {score}/10")
        print(f"    └─ {data.get('reason', 'No reason provided')}")
    
    print(f"\n  {'OVERALL SCORE':.<25} {judge_result.get('overall_score', 0)}/10")
    print(f"  {'STATUS':.<25} {'PASSED' if judge_result.get('pass') else 'NEEDS REVISION'}")
    
    if judge_result.get('critical_issues'):
        print("\n  Critical Issues:")
        for issue in judge_result['critical_issues']:
            print(f"      - {issue}")
    
    if not judge_result.get('pass') and judge_result.get('suggestions'):
        print("\n  Suggestions for improvement:")
        for suggestion in judge_result['suggestions']:
            print(f"      - {suggestion}")


# ============================================================================
# MAIN INTERACTIVE FLOW
# ============================================================================

def main():
    print("""
    ============================================================
    
         MAGICAL BEDTIME STORY GENERATOR
    
         For children ages 5-10
         Powered by AI
    
    ============================================================
    """)
    
    # Step 1: Get user request
    print("What kind of story would you like to hear tonight?")
    print("(Example: 'A story about a brave turtle who wants to fly')\n")
    user_request = input("Your story idea: ").strip()
    
    if not user_request:
        user_request = "A story about a brave little turtle who dreams of flying and makes an unlikely friend"
        print(f"\nUsing example: {user_request}")
    
    # Step 2: Detect genre
    print_divider("ANALYZING YOUR REQUEST")
    print("Detecting story genre and themes...")
    genre_info = detect_genre(user_request)
    print(f"   Genre: {genre_info.get('genre', 'adventure')}")
    print(f"   Tone: {genre_info.get('suggested_tone', 'heartwarming')}")
    print(f"   Themes: {', '.join(genre_info.get('themes', []))}")
    
    # Step 3: Generate and show outline
    print_divider("CREATING STORY OUTLINE")
    print("Crafting your story outline...")
    outline = generate_outline(user_request, genre_info)
    
    print(f"\n   Title: {outline.get('title', 'Untitled')}")
    print(f"\n   Characters:")
    for char in outline.get('characters', []):
        print(f"      - {char.get('name')}: {char.get('description')}")
    print(f"\n   Setting: {outline.get('setting', 'Unknown')}")
    print(f"\n   Plot:")
    plot = outline.get('plot', {})
    print(f"      Beginning: {plot.get('beginning', '')}")
    print(f"      Middle: {plot.get('middle', '')}")
    print(f"      End: {plot.get('end', '')}")
    print(f"\n   Moral: {outline.get('moral', 'Unknown')}")
    
    # Step 4: User approves or tweaks outline
    print("\n" + "-"*50)
    print("Does this outline look good? You can:")
    print("  [enter] - Continue with this outline")
    print("  [type changes] - Describe what you'd like to change")
    
    outline_feedback = input("\nYour choice: ").strip()
    
    if outline_feedback:
        print("\nAdjusting outline based on your feedback...")
        adjust_prompt = f"""Modify this story outline based on user feedback.

CURRENT OUTLINE:
{json.dumps(outline, indent=2)}

USER FEEDBACK: {outline_feedback}

Return the modified outline in the same JSON format. Keep what works, change what the user requested.
Only respond with JSON."""
        outline = call_model_json(adjust_prompt, temperature=0.5)
        print("Outline updated!")
    
    # Step 5: Generate story with judge loop
    print_divider("WRITING YOUR STORY")
    
    max_revisions = 3
    revision_count = 0
    story = None
    judge_result = None
    
    while revision_count < max_revisions:
        revision_feedback = None
        if judge_result and not judge_result.get('pass'):
            revision_feedback = "; ".join(judge_result.get('suggestions', []) + judge_result.get('critical_issues', []))
        
        print(f"{'Writing' if revision_count == 0 else 'Revising'} story (attempt {revision_count + 1}/{max_revisions})...")
        story = generate_story(outline, genre_info, revision_feedback)
        
        # Extract characters for consistency check
        print("Checking character consistency...")
        character_analysis = extract_characters(story, outline.get('characters', []))
        
        # Judge the story
        print("Evaluating story quality...")
        judge_result = judge_story(story, outline, character_analysis)
        
        print_judge_results(judge_result)
        
        if judge_result.get('pass'):
            print("\nStory passed quality check!")
            break
        else:
            revision_count += 1
            if revision_count < max_revisions:
                print(f"\nRevising story to address issues...")
    
    if not judge_result.get('pass'):
        print("\nStory didn't fully pass after revisions, but here's the best version!")
    
    # Step 6: Display the story
    print_divider("YOUR STORY")
    read_time = calculate_read_time(story)
    print(f"{read_time['read_time_display']} ({read_time['word_count']} words)\n")
    print(story)
    
    # Step 7: User feedback loop
    while True:
        print("\n" + "-"*50)
        print("What would you like to do?")
        print("  [enter] - I love it! Show me the moral")
        print("  [type feedback] - Make changes (e.g., 'make it funnier', 'add a dragon')")
        print("  [quit] - Exit")
        
        user_feedback = input("\nYour choice: ").strip().lower()
        
        if user_feedback == 'quit':
            print("\nSweet dreams! Goodbye!")
            return
        elif user_feedback == '':
            break
        else:
            print(f"\nRevising story based on your feedback: '{user_feedback}'")
            story = generate_story(outline, genre_info, revision_feedback=user_feedback)
            
            # Re-evaluate
            character_analysis = extract_characters(story, outline.get('characters', []))
            judge_result = judge_story(story, outline, character_analysis)
            
            print_divider("REVISED STORY")
            read_time = calculate_read_time(story)
            print(f"{read_time['read_time_display']} ({read_time['word_count']} words)\n")
            print(story)
            print_judge_results(judge_result)
    
    # Step 8: Extract and display moral
    print_divider("THE MORAL OF THE STORY")
    moral_info = extract_moral(story)
    
    print(f"For Kids: {moral_info.get('moral_for_kids', 'Be kind and brave!')}")
    print(f"\nFor Parents: {moral_info.get('moral_for_parents', '')}")
    
    print("\nDiscussion Questions:")
    for i, question in enumerate(moral_info.get('discussion_questions', []), 1):
        print(f"   {i}. {question}")
    
    print_divider()
    print("The End! Sweet dreams!")
    print("\nThank you for using the Magical Bedtime Story Generator!")


if __name__ == "__main__":
    main()
