# Movie Recommender

A command-line app that recommends movies from the IMDb Top 250 based on the genres and runtime you choose.

## Features

- Select one or more genres: Action, Comedy, Drama, Horror, Sci-Fi, Romance
- Filter by runtime: under 90 minutes, 90–120 minutes, over 120 minutes, or no preference
- Browse up to 5 matching recommendations at a time
- View details for any recommendation (title, description, genres, runtime, content rating, vote count)
- Built-in instructions screen

## Requirements

- Python 3.6+
- No third-party packages (uses only `csv` and `ast` from the standard library)

## Running the App

From the repository root:

```bash
python movieApp.py
```

The app loads `imdb_top_250_movies_clean.csv` using a relative path, so run it from the directory that contains the CSV.

## Usage

The welcome menu offers three options:

| Input | Action |
| ----- | ------ |
| `1`   | Set your genre and runtime preferences |
| `2`   | Get movie recommendations |
| `3`   | Show instructions |

You must set your preferences with option `1` before requesting recommendations.

### Setting preferences

- **Genres:** enter one or more genres separated by spaces, either by number or by name.
  - `1` Action · `2` Comedy · `3` Drama · `4` Horror · `5` Sci-Fi · `6` Romance
  - Example: `1 3` or `action drama`
  - Unrecognized entries are ignored with a message.
- **Runtime:** enter `1` (< 90 min), `2` (90–120 min), `3` (> 120 min), or `4` (no preference).

### Browsing recommendations

At the recommendation list, enter a movie's number (1–5) or its exact title to see its details. Type `back` to return to the welcome page. From the details screen, press Enter to return to the list.

## Project Structure

```
cs361MainProject/
├── movieApp.py                     # Main program: menus, filtering, display
├── Movie.py                        # Movie class (title, description, genres, runtime, content rating, votes)
└── imdb_top_250_movies_clean.csv   # Dataset of the IMDb Top 250 movies
```

## Dataset

`imdb_top_250_movies_clean.csv` contains 250 movies with these columns:

`id`, `title`, `description`, `content_rating`, `budget`, `genres`, `runtime_minutes`, `num_votes`

## How It Works

1. `load_movies()` reads the CSV and builds a list of `Movie` objects.
2. `recomender()` keeps movies that share at least one selected genre, then applies the runtime filter.
3. `printList()` shows the first five matches, and `details()` shows the full record for the selected movie.


## Author

Owen Badzinski
