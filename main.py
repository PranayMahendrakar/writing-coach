"""
Creative Writing Coach
AI-powered constructive feedback system for creative writing
Author: Pranay M
"""

import ollama
import json
from datetime import datetime
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
import sys

console = Console()
MODEL = "llama3.2"
HISTORY_DIR = Path("writing_history")
HISTORY_DIR.mkdir(exist_ok=True)


# ============= Writing Analyzers =============

class NarrativeAnalyzer:
    """Analyze narrative structure and storytelling"""
    
    def analyze(self, text: str) -> dict:
        prompt = f"""Analyze this creative writing for narrative elements:

TEXT:
{text}

Provide detailed analysis of:
1. **Plot Structure**: Beginning, middle, end - are they clear? Pacing issues?
2. **Narrative Arc**: Rising action, climax, resolution - how well developed?
3. **Conflict**: Internal/external conflicts - are they compelling?
4. **Stakes**: What's at risk? Are stakes clear and meaningful?
5. **Hooks**: Opening hook effectiveness, chapter/section hooks
6. **Foreshadowing**: Subtle hints and setup for later events

Rate each element 1-10 and provide specific improvement suggestions.
Format as JSON with keys: plot_structure, narrative_arc, conflict, stakes, hooks, foreshadowing
Each should have: score (1-10), analysis (string), suggestions (list of strings)"""

        response = ollama.generate(model=MODEL, prompt=prompt)
        try:
            # Try to extract JSON from response
            text_resp = response['response']
            start = text_resp.find('{')
            end = text_resp.rfind('}') + 1
            if start != -1 and end > start:
                return json.loads(text_resp[start:end])
        except:
            pass
        return {"raw_analysis": response['response']}


class CharacterAnalyzer:
    """Analyze character development and dialogue"""
    
    def analyze(self, text: str) -> dict:
        prompt = f"""Analyze character development in this writing:

TEXT:
{text}

Analyze:
1. **Character Depth**: Are characters three-dimensional? Motivations clear?
2. **Character Voice**: Does each character sound distinct?
3. **Character Growth**: Is there meaningful development/change?
4. **Dialogue Quality**: Natural? Advances plot? Reveals character?
5. **Relationships**: How well are character dynamics portrayed?
6. **Show vs Tell**: Are character traits shown through actions?

For each identified character, provide specific feedback.
Rate overall character work 1-10 and provide actionable improvements.
Format as JSON."""

        response = ollama.generate(model=MODEL, prompt=prompt)
        try:
            text_resp = response['response']
            start = text_resp.find('{')
            end = text_resp.rfind('}') + 1
            if start != -1 and end > start:
                return json.loads(text_resp[start:end])
        except:
            pass
        return {"raw_analysis": response['response']}


class ProseAnalyzer:
    """Analyze prose style and language"""
    
    def analyze(self, text: str) -> dict:
        prompt = f"""Analyze the prose quality and style:

TEXT:
{text}

Evaluate:
1. **Sentence Variety**: Mix of lengths and structures?
2. **Word Choice**: Precise, evocative vocabulary?
3. **Rhythm and Flow**: Does the prose read smoothly?
4. **Voice**: Is there a distinct authorial voice?
5. **Imagery**: Effective sensory details and descriptions?
6. **Purple Prose**: Any overwriting or unnecessary flourishes?
7. **Clichés**: Overused phrases or tired expressions?
8. **Passive Voice**: Appropriate use of active/passive?

Identify 3-5 specific sentences that could be improved and show how.
Rate prose quality 1-10.
Format as JSON."""

        response = ollama.generate(model=MODEL, prompt=prompt)
        try:
            text_resp = response['response']
            start = text_resp.find('{')
            end = text_resp.rfind('}') + 1
            if start != -1 and end > start:
                return json.loads(text_resp[start:end])
        except:
            pass
        return {"raw_analysis": response['response']}


class GenreAnalyzer:
    """Analyze genre conventions and expectations"""
    
    GENRES = ["Fantasy", "Science Fiction", "Romance", "Mystery", "Thriller", 
              "Literary Fiction", "Horror", "Historical Fiction", "Young Adult"]
    
    def analyze(self, text: str, genre: str = None) -> dict:
        genre_context = f"This is intended as {genre}." if genre else "Identify the likely genre."
        
        prompt = f"""Analyze genre conventions in this writing:
{genre_context}

TEXT:
{text}

Evaluate:
1. **Genre Identification**: What genre does this read as?
2. **Convention Adherence**: Does it meet genre expectations?
3. **Tropes**: Which genre tropes are present? Used well or clichéd?
4. **Reader Expectations**: Will genre readers be satisfied?
5. **Unique Elements**: What makes this stand out in its genre?
6. **Market Fit**: How publishable is this for its genre?

Provide specific genre-appropriate feedback and suggestions.
Format as JSON."""

        response = ollama.generate(model=MODEL, prompt=prompt)
        try:
            text_resp = response['response']
            start = text_resp.find('{')
            end = text_resp.rfind('}') + 1
            if start != -1 and end > start:
                return json.loads(text_resp[start:end])
        except:
            pass
        return {"raw_analysis": response['response']}


class EmotionalImpactAnalyzer:
    """Analyze emotional resonance and impact"""
    
    def analyze(self, text: str) -> dict:
        prompt = f"""Analyze emotional impact of this writing:

TEXT:
{text}

Evaluate:
1. **Emotional Beats**: Key emotional moments - are they earned?
2. **Reader Connection**: Will readers care about what happens?
3. **Tension Building**: Emotional tension and release patterns
4. **Vulnerability**: Are characters emotionally authentic?
5. **Universal Themes**: Does it tap into universal human experiences?
6. **Catharsis**: Does the writing provide emotional resolution?

Identify the strongest and weakest emotional moments.
Rate emotional impact 1-10 and suggest improvements.
Format as JSON."""

        response = ollama.generate(model=MODEL, prompt=prompt)
        try:
            text_resp = response['response']
            start = text_resp.find('{')
            end = text_resp.rfind('}') + 1
            if start != -1 and end > start:
                return json.loads(text_resp[start:end])
        except:
            pass
        return {"raw_analysis": response['response']}


# ============= Feedback Generator =============

class WritingCoach:
    """Main writing coach that provides comprehensive feedback"""
    
    def __init__(self):
        self.narrative = NarrativeAnalyzer()
        self.character = CharacterAnalyzer()
        self.prose = ProseAnalyzer()
        self.genre = GenreAnalyzer()
        self.emotional = EmotionalImpactAnalyzer()
    
    def full_review(self, text: str, genre: str = None) -> dict:
        """Perform comprehensive writing review"""
        results = {}
        
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}")) as progress:
            task = progress.add_task("Analyzing narrative...", total=None)
            results['narrative'] = self.narrative.analyze(text)
            
            progress.update(task, description="Analyzing characters...")
            results['character'] = self.character.analyze(text)
            
            progress.update(task, description="Analyzing prose...")
            results['prose'] = self.prose.analyze(text)
            
            progress.update(task, description="Analyzing genre fit...")
            results['genre'] = self.genre.analyze(text, genre)
            
            progress.update(task, description="Analyzing emotional impact...")
            results['emotional'] = self.emotional.analyze(text)
            
            progress.update(task, description="Generating summary...")
            results['summary'] = self._generate_summary(results, text)
        
        return results
    
    def _generate_summary(self, analyses: dict, original_text: str) -> str:
        """Generate overall feedback summary"""
        prompt = f"""Based on these analyses, provide a comprehensive, encouraging, and constructive summary:

Analyses: {json.dumps(analyses, indent=2, default=str)[:3000]}

Create a feedback summary that:
1. Starts with genuine praise for what works well
2. Identifies the top 3 areas for improvement
3. Provides specific, actionable next steps
4. Ends with encouragement

Be like a supportive mentor - honest but kind. Focus on helping the writer grow.
Keep it concise but valuable."""

        response = ollama.generate(model=MODEL, prompt=prompt)
        return response['response']
    
    def quick_feedback(self, text: str) -> str:
        """Get quick, high-level feedback"""
        prompt = f"""Provide quick constructive feedback on this writing:

TEXT:
{text[:2000]}

Give:
1. One thing that works really well
2. One thing to focus on improving
3. One specific suggestion for the next draft

Be encouraging and constructive. Keep it brief but helpful."""

        response = ollama.generate(model=MODEL, prompt=prompt)
        return response['response']
    
    def line_edit(self, text: str) -> str:
        """Provide line-level editing suggestions"""
        prompt = f"""Provide line-level editing for this text:

TEXT:
{text[:1500]}

For problematic sentences:
- Quote the original
- Explain the issue
- Provide a revised version

Focus on:
- Clarity
- Concision
- Impact
- Flow

Provide 5-10 specific line edits."""

        response = ollama.generate(model=MODEL, prompt=prompt)
        return response['response']
    
    def brainstorm(self, text: str, aspect: str) -> str:
        """Brainstorm improvements for specific aspect"""
        prompt = f"""Help brainstorm improvements for {aspect} in this writing:

TEXT:
{text[:1500]}

Generate 5-7 creative ideas to strengthen the {aspect}.
Be specific and imaginative.
Consider what would make this truly memorable."""

        response = ollama.generate(model=MODEL, prompt=prompt)
        return response['response']


# ============= Writing Exercises =============

class WritingExercises:
    """Generate targeted writing exercises"""
    
    def generate_exercise(self, weakness: str) -> str:
        """Generate exercise targeting a specific weakness"""
        prompt = f"""Create a writing exercise to improve: {weakness}

The exercise should:
1. Be completable in 15-30 minutes
2. Focus specifically on this skill
3. Include clear instructions
4. Provide an example if helpful
5. Explain why this helps

Make it engaging and practical."""

        response = ollama.generate(model=MODEL, prompt=prompt)
        return response['response']
    
    def daily_prompt(self, genre: str = None) -> str:
        """Generate a daily writing prompt"""
        genre_spec = f" in the {genre} genre" if genre else ""
        
        prompt = f"""Generate an inspiring creative writing prompt{genre_spec}.

Include:
1. A unique scenario or situation
2. A compelling character or perspective
3. An interesting constraint or challenge
4. Suggested length (flash fiction, short story, scene)

Make it fresh and inspiring, avoiding clichés."""

        response = ollama.generate(model=MODEL, prompt=prompt)
        return response['response']


# ============= History Tracking =============

class WritingHistory:
    """Track writing progress over time"""
    
    def __init__(self):
        self.history_file = HISTORY_DIR / "progress.json"
        self.history = self._load()
    
    def _load(self) -> list:
        if self.history_file.exists():
            return json.loads(self.history_file.read_text())
        return []
    
    def _save(self):
        self.history_file.write_text(json.dumps(self.history, indent=2, default=str))
    
    def add_session(self, word_count: int, scores: dict, notes: str = ""):
        """Record a writing session"""
        session = {
            "date": datetime.now().isoformat(),
            "word_count": word_count,
            "scores": scores,
            "notes": notes
        }
        self.history.append(session)
        self._save()
    
    def get_progress(self) -> dict:
        """Get progress summary"""
        if not self.history:
            return {"message": "No history yet"}
        
        total_words = sum(s.get('word_count', 0) for s in self.history)
        sessions = len(self.history)
        
        # Calculate average scores
        all_scores = {}
        for session in self.history:
            for key, value in session.get('scores', {}).items():
                if isinstance(value, (int, float)):
                    if key not in all_scores:
                        all_scores[key] = []
                    all_scores[key].append(value)
        
        avg_scores = {k: sum(v)/len(v) for k, v in all_scores.items() if v}
        
        return {
            "total_sessions": sessions,
            "total_words": total_words,
            "average_scores": avg_scores,
            "recent_sessions": self.history[-5:]
        }


# ============= CLI Interface =============

def show_banner():
    """Display application banner"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║            ✍️  Creative Writing Coach  ✍️                     ║
║              AI-Powered Writing Feedback                      ║
║                   Author: Pranay M                            ║
╚══════════════════════════════════════════════════════════════╝
    """
    console.print(Panel(banner, style="bold magenta"))


def show_menu():
    """Display main menu"""
    table = Table(title="Writing Coach Menu", show_header=False, box=None)
    table.add_column("Option", style="cyan")
    table.add_column("Description")
    
    table.add_row("1", "📝 Full Writing Review")
    table.add_row("2", "⚡ Quick Feedback")
    table.add_row("3", "✏️  Line-Level Editing")
    table.add_row("4", "📖 Narrative Analysis")
    table.add_row("5", "👥 Character Analysis")
    table.add_row("6", "🎨 Prose Style Analysis")
    table.add_row("7", "💡 Brainstorm Improvements")
    table.add_row("8", "🏋️  Writing Exercises")
    table.add_row("9", "📊 View Progress")
    table.add_row("0", "🚪 Exit")
    
    console.print(table)


def get_text_input() -> str:
    """Get text input from user"""
    console.print("\n[cyan]Enter your text (paste and press Enter twice to finish):[/cyan]")
    lines = []
    empty_count = 0
    
    while True:
        try:
            line = input()
            if line == "":
                empty_count += 1
                if empty_count >= 2:
                    break
            else:
                empty_count = 0
            lines.append(line)
        except EOFError:
            break
    
    return "\n".join(lines).strip()


def full_review():
    """Perform full writing review"""
    text = get_text_input()
    if not text:
        console.print("[red]No text provided[/red]")
        return
    
    genre = Prompt.ask("Genre (optional)", default="")
    
    coach = WritingCoach()
    results = coach.full_review(text, genre if genre else None)
    
    # Display results
    console.print("\n[bold green]═══ Full Writing Review ═══[/bold green]\n")
    
    if 'summary' in results:
        console.print(Panel(results['summary'], title="Summary", border_style="green"))
    
    for section in ['narrative', 'character', 'prose', 'genre', 'emotional']:
        if section in results:
            data = results[section]
            if isinstance(data, dict) and 'raw_analysis' in data:
                console.print(Panel(data['raw_analysis'], title=section.title()))
            else:
                console.print(Panel(json.dumps(data, indent=2, default=str), title=section.title()))
    
    # Track progress
    word_count = len(text.split())
    history = WritingHistory()
    history.add_session(word_count, {}, "Full review completed")
    console.print(f"\n[dim]Session recorded: {word_count} words[/dim]")


def quick_feedback():
    """Get quick feedback"""
    text = get_text_input()
    if not text:
        console.print("[red]No text provided[/red]")
        return
    
    coach = WritingCoach()
    
    with Progress(SpinnerColumn(), TextColumn("Analyzing...")) as progress:
        task = progress.add_task("", total=None)
        feedback = coach.quick_feedback(text)
    
    console.print("\n")
    console.print(Panel(feedback, title="Quick Feedback", border_style="cyan"))


def line_editing():
    """Get line-level edits"""
    text = get_text_input()
    if not text:
        console.print("[red]No text provided[/red]")
        return
    
    coach = WritingCoach()
    
    with Progress(SpinnerColumn(), TextColumn("Analyzing...")) as progress:
        task = progress.add_task("", total=None)
        edits = coach.line_edit(text)
    
    console.print("\n")
    console.print(Markdown(edits))


def narrative_only():
    """Analyze narrative only"""
    text = get_text_input()
    if not text:
        return
    
    analyzer = NarrativeAnalyzer()
    
    with Progress(SpinnerColumn(), TextColumn("Analyzing narrative...")) as progress:
        task = progress.add_task("", total=None)
        result = analyzer.analyze(text)
    
    if 'raw_analysis' in result:
        console.print(Panel(result['raw_analysis'], title="Narrative Analysis"))
    else:
        console.print(Panel(json.dumps(result, indent=2), title="Narrative Analysis"))


def character_only():
    """Analyze characters only"""
    text = get_text_input()
    if not text:
        return
    
    analyzer = CharacterAnalyzer()
    
    with Progress(SpinnerColumn(), TextColumn("Analyzing characters...")) as progress:
        task = progress.add_task("", total=None)
        result = analyzer.analyze(text)
    
    if 'raw_analysis' in result:
        console.print(Panel(result['raw_analysis'], title="Character Analysis"))
    else:
        console.print(Panel(json.dumps(result, indent=2), title="Character Analysis"))


def prose_only():
    """Analyze prose only"""
    text = get_text_input()
    if not text:
        return
    
    analyzer = ProseAnalyzer()
    
    with Progress(SpinnerColumn(), TextColumn("Analyzing prose...")) as progress:
        task = progress.add_task("", total=None)
        result = analyzer.analyze(text)
    
    if 'raw_analysis' in result:
        console.print(Panel(result['raw_analysis'], title="Prose Analysis"))
    else:
        console.print(Panel(json.dumps(result, indent=2), title="Prose Analysis"))


def brainstorm():
    """Brainstorm improvements"""
    text = get_text_input()
    if not text:
        return
    
    aspects = ["plot", "characters", "dialogue", "setting", "pacing", "conflict", "theme"]
    console.print("\n[cyan]What aspect would you like to brainstorm?[/cyan]")
    for i, aspect in enumerate(aspects, 1):
        console.print(f"  {i}. {aspect.title()}")
    
    choice = Prompt.ask("Select", default="1")
    try:
        aspect = aspects[int(choice) - 1]
    except:
        aspect = "overall story"
    
    coach = WritingCoach()
    
    with Progress(SpinnerColumn(), TextColumn("Brainstorming...")) as progress:
        task = progress.add_task("", total=None)
        ideas = coach.brainstorm(text, aspect)
    
    console.print("\n")
    console.print(Panel(ideas, title=f"Brainstorm: {aspect.title()}", border_style="yellow"))


def writing_exercises():
    """Get writing exercises"""
    exercises = WritingExercises()
    
    console.print("\n[cyan]What would you like to work on?[/cyan]")
    weaknesses = ["dialogue", "description", "pacing", "character voice", 
                  "showing vs telling", "tension building", "opening hooks"]
    
    for i, w in enumerate(weaknesses, 1):
        console.print(f"  {i}. {w.title()}")
    console.print(f"  {len(weaknesses)+1}. Daily Writing Prompt")
    
    choice = Prompt.ask("Select", default="1")
    
    with Progress(SpinnerColumn(), TextColumn("Generating...")) as progress:
        task = progress.add_task("", total=None)
        
        try:
            idx = int(choice) - 1
            if idx == len(weaknesses):
                genre = Prompt.ask("Genre (optional)", default="")
                result = exercises.daily_prompt(genre if genre else None)
            else:
                result = exercises.generate_exercise(weaknesses[idx])
        except:
            result = exercises.daily_prompt()
    
    console.print("\n")
    console.print(Panel(result, title="Writing Exercise", border_style="green"))


def view_progress():
    """View writing progress"""
    history = WritingHistory()
    progress = history.get_progress()
    
    if 'message' in progress:
        console.print(f"[yellow]{progress['message']}[/yellow]")
        return
    
    table = Table(title="Your Writing Progress")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Total Sessions", str(progress['total_sessions']))
    table.add_row("Total Words Written", str(progress['total_words']))
    
    if progress['average_scores']:
        for key, value in progress['average_scores'].items():
            table.add_row(f"Avg {key}", f"{value:.1f}")
    
    console.print(table)
    
    if progress['recent_sessions']:
        console.print("\n[bold]Recent Sessions:[/bold]")
        for session in progress['recent_sessions']:
            date = session['date'][:10]
            words = session.get('word_count', 0)
            console.print(f"  • {date}: {words} words")


def main():
    """Main entry point"""
    show_banner()
    
    # Check Ollama
    try:
        ollama.list()
    except Exception:
        console.print("[red]Error: Ollama not running. Start with: ollama serve[/red]")
        sys.exit(1)
    
    while True:
        show_menu()
        choice = Prompt.ask("\nSelect option", default="0")
        
        if choice == "0":
            console.print("[yellow]Keep writing! ✍️[/yellow]")
            break
        elif choice == "1":
            full_review()
        elif choice == "2":
            quick_feedback()
        elif choice == "3":
            line_editing()
        elif choice == "4":
            narrative_only()
        elif choice == "5":
            character_only()
        elif choice == "6":
            prose_only()
        elif choice == "7":
            brainstorm()
        elif choice == "8":
            writing_exercises()
        elif choice == "9":
            view_progress()
        else:
            console.print("[red]Invalid option[/red]")
        
        console.print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    main()
