# Chess Game

A complete, feature-rich chess game built with Python and Pygame. Play against a friend locally or challenge the AI in single-player mode!

## Features

### Game Modes
- **Single Player**: Play against an AI opponent with adjustable difficulty
- **Two Players**: Play locally with a friend on the same computer

### Complete Chess Rules
- All standard chess piece movements (Pawn, Knight, Bishop, Rook, Queen, King)
- Special moves:
  - Castling (both kingside and queenside)
  - En passant captures
  - Pawn promotion with piece selection dialog
- Move validation ensuring no illegal moves (including moves that would put king in check)

### Game End Conditions
- **Checkmate detection**: Game ends when a king is checkmated
- **Stalemate detection**: Draw when no legal moves available but not in check
- **Insufficient material**: Automatic draw when checkmate is impossible
- **50-move rule**: Draw after 50 moves without pawn move or capture
- **Threefold repetition**: Draw when same position occurs three times

### User Interface
- **Move History Panel**: Track all moves with algebraic notation
- **Captured Pieces Display**: See which pieces have been captured
- **Check Indicator**: Visual warning when king is in check
- **Move Highlighting**: See last move and valid moves for selected piece
- **Game Over Screen**: Clear display of winner or draw reason
- **Multiple Themes**: 4 color themes to choose from

### AI Features (Single Player)
- Minimax algorithm with alpha-beta pruning
- Adjustable search depth (default: 3 levels)
- Material and positional evaluation
- Mobility-based scoring

### Quality of Life
- **Undo Move**: Take back your last move(s)
- **Drag and Drop**: Intuitive piece movement
- **Sound Effects**: Different sounds for moves and captures
- **Reset Game**: Start a new game anytime
- **Hover Effects**: Visual feedback on piece selection

## Controls

### Keyboard Shortcuts
- **R**: Reset game (returns to menu)
- **T**: Change theme (cycle through 4 themes)
- **U**: Undo last move
- **ESC**: Exit menu or quit game

### Mouse Controls
- **Click and Drag**: Select and move pieces
- **Click**: Select pieces and make moves

### Menu Navigation
- **Arrow Keys**: Navigate menu options
- **Enter**: Confirm selection

## Installation

### Requirements
- Python 3.7 or higher
- Pygame library

### Setup
1. Clone this repository:
```bash
git clone <repository-url>
cd basic-chess-game
```

2. Install dependencies:
```bash
pip install pygame
```

3. Run the game:
```bash
python src/main.py
```

## Project Structure

```
basic-chess-game/
├── src/
│   ├── main.py          # Main game loop and event handling
│   ├── game.py          # Game state management
│   ├── board.py         # Chess board logic and move validation
│   ├── piece.py         # Chess piece classes
│   ├── move.py          # Move representation
│   ├── square.py        # Board square representation
│   ├── dragger.py       # Drag and drop functionality
│   ├── ai.py            # AI opponent logic
│   ├── menu.py          # Menu and dialogs
│   ├── config.py        # Game configuration
│   ├── theme.py         # Color themes
│   ├── const.py         # Constants
│   ├── color.py         # Color utilities
│   └── sound.py         # Sound management
├── assets/
│   ├── images/          # Chess piece images
│   │   ├── imgs-80px/   # Standard size pieces
│   │   └── imgs-128px/  # Large size for dragging
│   └── sounds/          # Sound effects
│       ├── move.wav     # Move sound
│       └── capture.wav  # Capture sound
└── README.md            # This file
```

## How to Play

1. **Starting the Game**
   - Run the game and select your preferred mode from the menu
   - In single-player, you play as white against the AI (black)

2. **Making Moves**
   - Click and drag a piece to move it
   - Valid moves will be highlighted
   - Release the piece on a valid square to complete the move

3. **Special Moves**
   - **Castling**: Move your king 2 squares toward a rook (if conditions are met)
   - **En Passant**: Capture a pawn that just moved 2 squares forward
   - **Promotion**: When a pawn reaches the end, select which piece to promote to

4. **Game End**
   - The game automatically detects checkmate, stalemate, and draw conditions
   - Press R to start a new game

## AI Difficulty

The AI difficulty can be adjusted by changing the depth parameter in `src/main.py`:
- Depth 2: Easy (faster but weaker)
- Depth 3: Medium (default, good balance)
- Depth 4: Hard (slower but stronger)

## Customization

### Changing Themes
Press **T** during gameplay to cycle through themes:
- Green (Classic)
- Brown (Wood)
- Blue (Ocean)
- Gray (Stone)

### Adding New Themes
Edit `src/config.py` to add custom color themes.

## Technical Details

### Move Validation
- All moves are validated to ensure they follow chess rules
- Check detection prevents illegal moves that would expose the king
- Special move conditions (castling, en passant) are properly enforced

### AI Algorithm
The AI uses:
- Minimax algorithm for optimal move selection
- Alpha-beta pruning for performance optimization
- Material evaluation (piece values)
- Positional evaluation (piece placement)
- Mobility scoring (available moves)

### Performance
- Efficient move generation and validation
- Optimized board copying for AI search
- Smooth 60 FPS gameplay

## Known Limitations

- AI difficulty is fixed (can be changed in code)
- No online multiplayer
- No game save/load functionality
- No move time limits/chess clock (basic timer removed for simplicity)

## Future Enhancements

Potential features for future versions:
- Adjustable AI difficulty in menu
- Save and load games
- Game analysis mode
- Opening book for AI
- Online multiplayer
- Chess puzzles
- Game replays

## Credits

- Chess piece images: Standard chess piece icons
- Sound effects: Classic chess move sounds
- Developed with Python and Pygame

## License

This project is open source and available for educational purposes.

## Troubleshooting

### Game won't start
- Ensure Python 3.7+ is installed
- Verify Pygame is installed: `pip install pygame`
- Check that all asset files are present

### AI is too slow
- Reduce AI depth in `src/main.py` (line 20)
- Close other applications to free up CPU

### Graphics issues
- Update your graphics drivers
- Try running in windowed mode

## Support

For issues or questions, please create an issue in the repository.

---

Enjoy playing chess!
