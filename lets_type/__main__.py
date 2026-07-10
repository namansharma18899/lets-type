import curses
import time
from typing import List, Tuple
from lets_type.utils import get_fresh_quote, get_feedback_message


class GameState:
    MENU = "menu"
    PLAYING = "playing"
    RESULTS = "results"


class TypingGame:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.state = GameState.MENU
        self.setup_colors()

    def setup_colors(self):
        curses.start_color()
        curses.use_default_colors()

        # Modern color scheme
        curses.init_pair(1, curses.COLOR_CYAN, -1)      # Title/headers - cyan
        curses.init_pair(2, curses.COLOR_RED, -1)       # Errors - red
        curses.init_pair(3, curses.COLOR_GREEN, -1)     # Correct - green
        curses.init_pair(4, curses.COLOR_YELLOW, -1)    # Highlight - yellow
        curses.init_pair(5, curses.COLOR_MAGENTA, -1)   # Stats labels - magenta
        curses.init_pair(6, curses.COLOR_WHITE, -1)     # Normal text - white
        curses.init_pair(7, curses.COLOR_BLACK, curses.COLOR_CYAN)  # Inverted header

    def draw_box(self, y: int, x: int, height: int, width: int, title: str = ""):
        """Draw a modern box with optional title."""
        # Top border
        self.stdscr.addstr(y, x, "┌" + "─" * (width - 2) + "┐", curses.color_pair(1))

        # Side borders
        for i in range(1, height - 1):
            if y + i < curses.LINES:
                self.stdscr.addstr(y + i, x, "│", curses.color_pair(1))
                self.stdscr.addstr(y + i, x + width - 1, "│", curses.color_pair(1))

        # Bottom border
        if y + height - 1 < curses.LINES:
            self.stdscr.addstr(y + height - 1, x, "└" + "─" * (width - 2) + "┘", curses.color_pair(1))

        # Title
        if title:
            title_text = f" {title} "
            title_x = x + (width - len(title_text)) // 2
            self.stdscr.addstr(y, title_x, title_text, curses.color_pair(7) | curses.A_BOLD)

    def center_text(self, y: int, text: str, color_pair: int = 6, attr=0):
        """Draw centered text."""
        height, width = self.stdscr.getmaxyx()
        x = max(0, (width - len(text)) // 2)
        if 0 <= y < height and x + len(text) < width:
            self.stdscr.addstr(y, x, text, curses.color_pair(color_pair) | attr)

    def show_menu(self):
        """Display the welcome menu."""
        self.stdscr.clear()
        height, width = self.stdscr.getmaxyx()

        # ASCII art title
        title_lines = [
            "╦  ╔═╗╔╦╗╔═╗  ╔╦╗╦ ╦╔═╗╔═╗",
            "║  ║╣  ║ ╚═╗   ║ ╚╦╝╠═╝║╣ ",
            "╩═╝╚═╝ ╩ ╚═╝   ╩  ╩ ╩  ╚═╝",
        ]

        start_y = max(2, height // 4)
        for i, line in enumerate(title_lines):
            self.center_text(start_y + i, line, 1, curses.A_BOLD)

        # Subtitle
        self.center_text(start_y + 5, "A Modern Terminal Typing Test", 4)

        # Instructions box
        box_width = min(60, width - 4)
        box_height = 10
        box_x = (width - box_width) // 2
        box_y = start_y + 8

        self.draw_box(box_y, box_x, box_height, box_width, "Instructions")

        instructions = [
            "Type the quote as fast and accurately as you can",
            "Use BACKSPACE to correct mistakes",
            "Press ENTER when finished",
            "",
            "Press any key to start..."
        ]

        for i, line in enumerate(instructions):
            text_y = box_y + 2 + i
            text_x = box_x + (box_width - len(line)) // 2
            if text_y < height:
                self.stdscr.addstr(text_y, text_x, line, curses.color_pair(6))

        # Footer
        self.center_text(height - 2, "Created by Naman Sharma", 4)

        self.stdscr.refresh()
        self.stdscr.getch()

    def play_round(self) -> Tuple[float, float, int]:
        """Play a typing round. Returns (wpm, accuracy, elapsed_seconds)."""
        # Fetch quote
        quote = get_fresh_quote()
        if not quote:
            quote = "The quick brown fox jumps over the lazy dog. Pack my box with five dozen liquor jugs."

        # Game state
        typed_chars: List[str] = []
        errors_at: set = set()
        start_time = None

        curses.curs_set(1)  # Show cursor

        while True:
            self.stdscr.clear()
            height, width = self.stdscr.getmaxyx()

            # Title
            self.center_text(1, "TYPE THE TEXT BELOW", 1, curses.A_BOLD)

            # Calculate quote display area
            quote_box_width = min(len(quote) + 4, width - 4)
            quote_box_x = (width - quote_box_width) // 2
            quote_box_y = 4

            # Draw quote box
            self.draw_box(quote_box_y, quote_box_x, 5, quote_box_width, "Quote")

            # Display quote with color coding
            quote_y = quote_box_y + 2
            quote_x = quote_box_x + 2
            cursor_pos = len(typed_chars)

            for i, char in enumerate(quote):
                if quote_x + i >= width - 2:
                    break

                if i < cursor_pos:
                    # Already typed
                    if i in errors_at:
                        color = curses.color_pair(2) | curses.A_BOLD  # Red for errors
                    else:
                        color = curses.color_pair(3)  # Green for correct
                elif i == cursor_pos:
                    # Current character (highlighted)
                    color = curses.color_pair(4) | curses.A_REVERSE
                else:
                    # Not yet typed
                    color = curses.color_pair(6)

                self.stdscr.addstr(quote_y, quote_x + i, char, color)

            # Progress bar
            progress = len(typed_chars) / len(quote) if quote else 0
            bar_width = quote_box_width - 4
            bar_y = quote_box_y + 6
            bar_x = quote_box_x + 2

            filled = int(bar_width * progress)
            bar = "█" * filled + "░" * (bar_width - filled)

            if bar_y < height:
                self.stdscr.addstr(bar_y, bar_x, bar, curses.color_pair(3))
                percentage = f"{int(progress * 100)}%"
                self.stdscr.addstr(bar_y, bar_x + bar_width + 2, percentage, curses.color_pair(4))

            # Live stats
            if start_time:
                elapsed = time.time() - start_time
                current_wpm = (len(typed_chars) / 5) / (elapsed / 60) if elapsed > 0 else 0
                current_accuracy = ((len(typed_chars) - len(errors_at)) / len(typed_chars) * 100) if typed_chars else 100

                stats_y = bar_y + 2
                self.center_text(stats_y, f"WPM: {current_wpm:.1f}  |  Accuracy: {current_accuracy:.1f}%", 5)

            # Instructions
            self.center_text(height - 3, "BACKSPACE: delete  |  ENTER: finish  |  ESC: quit", 4)

            # Position cursor
            cursor_x = quote_x + cursor_pos
            if cursor_x < width and quote_y < height:
                self.stdscr.move(quote_y, cursor_x)

            self.stdscr.refresh()

            # Check completion
            if len(typed_chars) >= len(quote):
                break

            # Get input
            try:
                key = self.stdscr.getch()
            except:
                continue

            # Start timer on first keypress
            if start_time is None and key not in [27, curses.KEY_RESIZE]:
                start_time = time.time()

            # Handle special keys
            if key == 27:  # ESC
                return None, None, None
            elif key == curses.KEY_RESIZE:
                continue
            elif key in [curses.KEY_BACKSPACE, 127, 8]:  # Backspace
                if typed_chars:
                    typed_chars.pop()
                    # Remove error mark if it was there
                    errors_at.discard(len(typed_chars))
            elif key == 10:  # Enter
                break
            elif 32 <= key <= 126:  # Printable characters
                char = chr(key)
                typed_chars.append(char)

                # Check if correct
                pos = len(typed_chars) - 1
                if pos < len(quote) and char != quote[pos]:
                    errors_at.add(pos)

        # Calculate final stats
        elapsed_time = time.time() - start_time if start_time else 1
        elapsed_minutes = elapsed_time / 60

        # WPM calculation (5 characters = 1 word)
        words_typed = len(typed_chars) / 5
        wpm = words_typed / elapsed_minutes if elapsed_minutes > 0 else 0

        # Accuracy calculation
        accuracy = ((len(typed_chars) - len(errors_at)) / len(typed_chars) * 100) if typed_chars else 0

        return wpm, accuracy, elapsed_time

    def show_results(self, wpm: float, accuracy: float, elapsed_time: float):
        """Display results screen."""
        curses.curs_set(0)  # Hide cursor
        self.stdscr.clear()
        height, width = self.stdscr.getmaxyx()

        # Title
        self.center_text(2, "RESULTS", 1, curses.A_BOLD)

        # Results box
        box_width = min(50, width - 4)
        box_height = 15
        box_x = (width - box_width) // 2
        box_y = 5

        self.draw_box(box_y, box_x, box_height, box_width, "Your Performance")

        # Stats
        stats_y = box_y + 2
        stats = [
            ("Speed", f"{wpm:.1f} WPM", 3),
            ("Accuracy", f"{accuracy:.1f}%", 3),
            ("Time", f"{elapsed_time:.1f} seconds", 6),
        ]

        for i, (label, value, color) in enumerate(stats):
            y = stats_y + i * 2
            # Label
            label_text = f"{label}:"
            self.stdscr.addstr(y, box_x + 5, label_text, curses.color_pair(5) | curses.A_BOLD)
            # Value
            value_x = box_x + box_width - len(value) - 5
            self.stdscr.addstr(y, value_x, value, curses.color_pair(color) | curses.A_BOLD)

        # Separator
        sep_y = stats_y + 7
        self.stdscr.addstr(sep_y, box_x + 2, "─" * (box_width - 4), curses.color_pair(1))

        # Feedback message
        feedback = get_feedback_message(wpm, accuracy)
        feedback_y = sep_y + 2

        # Wrap feedback if needed
        max_width = box_width - 8
        words = feedback.split()
        lines = []
        current_line = ""

        for word in words:
            if len(current_line) + len(word) + 1 <= max_width:
                current_line += word + " "
            else:
                lines.append(current_line.strip())
                current_line = word + " "
        if current_line:
            lines.append(current_line.strip())

        for i, line in enumerate(lines[:2]):  # Max 2 lines
            y = feedback_y + i
            x = box_x + (box_width - len(line)) // 2
            self.stdscr.addstr(y, x, line, curses.color_pair(4))

        # Options
        options_y = box_y + box_height + 2
        self.center_text(options_y, "Press 'r' to retry  |  Press 'q' to quit", 6, curses.A_BOLD)

        self.stdscr.refresh()

        # Wait for input
        while True:
            key = self.stdscr.getch()
            if key == ord('q'):
                return False
            elif key == ord('r'):
                return True

    def run(self):
        """Main game loop."""
        curses.curs_set(0)  # Hide cursor initially

        # Show menu
        self.show_menu()

        # Game loop
        while True:
            # Play round
            wpm, accuracy, elapsed_time = self.play_round()

            # Check if user quit during gameplay
            if wpm is None:
                break

            # Show results
            if not self.show_results(wpm, accuracy, elapsed_time):
                break


def main(stdscr):
    """Entry point for curses wrapper."""
    game = TypingGame(stdscr)
    game.run()


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        print("\nGracefully exiting...")
