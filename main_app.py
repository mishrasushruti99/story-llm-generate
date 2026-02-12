# main.py
import os
import time
from story_engine_gcp import StoryEngineGCP
from state_manager import StoryState
from config import Config, GENRES

def display_saves(saves_dir: str):
    """Display available save files"""
    saves = StoryState.list_saves(saves_dir)
    
    if not saves:
        return None
    
    print("\n=== Available Save Files ===")
    for i, save in enumerate(saves, 1):
        print(f"{i}. {save['protagonist']} - Chapter {save['chapter']} ({save['genre']})")
        print(f"   Last saved: {save['last_saved']}")
    
    return saves

def setup_story():
    """Initial story setup"""
    print("=== Interactive Story Creator (GCP Edition) ===\n")
    
    name = input("What's your protagonist's name? ")
    
    print("\nAvailable genres:")
    for i, genre in enumerate(GENRES, 1):
        print(f"{i}. {genre.capitalize()}")
    
    genre_choice = int(input("\nChoose genre (number): "))
    genre = GENRES[genre_choice - 1] if 1 <= genre_choice <= len(GENRES) else "fantasy"
    
    state = StoryState()
    state.protagonist.name = name
    state.genre = genre
    state.story_title = f"{name}'s {genre.capitalize()} Adventure"
    
    return state, {
        'genre': genre,
        'protagonist': state.protagonist,
        'situation': f"Introduce {name} in a {genre} setting"
    }

def main():
    # Load configuration
    config = Config()
    config.validate()
    
    # Check for existing saves
    saves = display_saves(config.app.saves_directory)
    
    if saves:
        load_choice = input("\nLoad existing save? (y/n): ").lower()
        if load_choice == 'y':
            save_num = int(input("Enter save number: "))
            if 1 <= save_num <= len(saves):
                state = StoryState.load(saves[save_num - 1]['filepath'])
                print(f"\nLoaded: {state.story_title}")
                print(f"Chapter {state.current_chapter}\n")
                
                context = {
                    'genre': state.genre,
                    'protagonist': state.protagonist,
                    'situation': state.get_context_summary()
                }
            else:
                state, context = setup_story()
        else:
            state, context = setup_story()
    else:
        state, context = setup_story()
    
    # Initialize engine
    engine = StoryEngineGCP(config.gcp.project_id, config.gcp.location)
    
    # Track playtime
    start_time = time.time()
    choices_since_save = 0
    
    # Generate opening scene (or continue from save)
    print("\n" + "="*50)
    narrative = engine.generate_scene(context)
    print(narrative)
    print("="*50 + "\n")
    
    # Main game loop
    try:
        while True:
            choices = engine.parse_choices(narrative)
            
            if not choices:
                print("\n[The story has ended]")
                state.metadata["endings_reached"] += 1
                break
            
            # Display choices
            print("\nWhat do you do?")
            for i, choice in enumerate(choices, 1):
                print(f"{i}. {choice}")
            print(f"{len(choices) + 1}. Save and quit")
            print(f"{len(choices) + 2}. View statistics")
            
            # Get user input
            try:
                choice_num = int(input("\nEnter choice number: "))
                
                # Save and quit
                if choice_num == len(choices) + 1:
                    filename = os.path.join(
                        config.app.saves_directory,
                        f"story_{state.protagonist.name}_{int(time.time())}.json"
                    )
                    state.total_playtime_seconds += int(time.time() - start_time)
                    state.save(filename)
                    print(f"\nStory saved to {filename}")
                    break
                
                # View statistics
                if choice_num == len(choices) + 2:
                    stats = state.get_statistics()
                    print("\n=== Story Statistics ===")
                    for key, value in stats.items():
                        print(f"{key.replace('_', ' ').title()}: {value}")
                    print("========================\n")
                    continue
                
                # Make choice
                if 1 <= choice_num <= len(choices):
                    selected = choices[choice_num - 1]
                    
                    # Update context
                    context['situation'] = state.get_context_summary() + f"\nLast choice: {selected}"
                    
                    # Generate next scene
                    print("\n" + "="*50)
                    narrative = engine.generate_scene(context, selected)
                    print(narrative)
                    print("="*50 + "\n")
                    
                    # Record choice
                    state.record_choice(selected, "continues")
                    state.current_chapter += 1
                    choices_since_save += 1
                    
                    # Auto-save
                    if choices_since_save >= config.app.auto_save_interval:
                        filename = os.path.join(
                            config.app.saves_directory,
                            f"autosave_{state.protagonist.name}.json"
                        )
                        state.total_playtime_seconds += int(time.time() - start_time)
                        state.save(filename)
                        print(f"[Auto-saved to {filename}]")
                        choices_since_save = 0
                        start_time = time.time()
                    
            except (ValueError, IndexError):
                print("Invalid choice, try again.")
            
    except KeyboardInterrupt:
        print("\n\nGame interrupted. Progress not saved.")
    except Exception as e:
        print(f"\nError occurred: {e}")
        # Emergency save
        filename = os.path.join(
            config.app.saves_directory,
            f"emergency_save_{int(time.time())}.json"
        )
        state.save(filename)
        print(f"Emergency save created: {filename}")

if __name__ == "__main__":
    main()