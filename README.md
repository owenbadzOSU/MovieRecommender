# Movie Recommender

A command-line app that recommends movies from the IMDb Top 250 based on the genres and runtime you choose. It also supports keyword search, a random pick, and spoken descriptions. These features are provided by four separate microservices that communicate with the app over ZeroMQ.

## Features

- Select one or more genres: Action, Comedy, Drama, Horror, Sci-Fi, Romance
- Filter by runtime: under 90 minutes, 90–120 minutes, over 120 minutes, or no preference
- Recommendations are shuffled each time, and the first 5 are listed
- Pick a random movie from your recommendations
- Search the collection by keyword
- Listen to a movie's description read aloud
- View details for any movie (title, description, genres, runtime, content rating, vote count)

## Architecture

`movieApp.py` is the client. It calls each microservice with a ZeroMQ `REQ` socket on `localhost`, sends one JSON request, and waits for one JSON reply.

| Service         | Port   | File               | Used for                              | Request                                        | Response                                   |
| --------------- | ------ | ------------------ | ------------------------------------- | ---------------------------------------------- | ------------------------------------------ |
| Search          | `5554` | `search.py`        | Keyword search (menu option 4)        | `{"action": "search", "keyword": str, "deck": [movie, ...]}` | `{"status": "success", "results": [movie, ...]}` |
| Shuffler        | `5555` | `shuffler.py`      | Shuffling recommendations             | `{"action": "shuffle", "deck": [movie, ...]}`  | `{"status": "success", "shuffled_deck": [movie, ...]}` |
| Text-to-speech  | `5556` | *not in this repo* | Reading a description aloud           | `{"text": str, "voice": "male"}`               | `{"file_path": str}` (audio file the app plays) |
| Random number   | `5558` | `randomNumber.py`  | Choosing a random recommendation      | `{"min": int, "max": int}`                     | `{"status": true, "number": int}`          |

Here `movie` is a JSON object with the fields `title`, `description`, `genres`, `runtime`, `content_rating`, and `num_votes`.

## Requirements

- Python 3.6+
- [pyzmq](https://pypi.org/project/pyzmq/)
- [playsound3](https://pypi.org/project/playsound3/) (plays the audio returned by the text-to-speech service)
- The text-to-speech microservice, which is a separate project not included in this repo

```bash
pip install pyzmq playsound3
```

## Running the App

Each microservice must be running before the feature that uses it is selected. The client waits indefinitely for a reply, so a missing service makes the app appear to hang.

1. In separate terminals, from the repository root, start the services included in this repo:

   ```bash
   python search.py         # port 5554
   python shuffler.py       # port 5555
   python randomNumber.py   # port 5558
   ```

2. Start the text-to-speech service from its own project so that it listens on port `5556`.
3. In another terminal, start the app:

   ```bash
   python movieApp.py
   ```

The app loads `imdb_top_250_movies_clean.csv` using a relative path, so run it from the directory that contains the CSV.

## Usage

The welcome menu offers four options:

| Input | Action |
| ----- | ------ |
| `1`   | Set your genre and runtime preferences |
| `2`   | Get movie recommendations |
| `3`   | Show instructions |
| `4`   | Search the movie collection |

You must set your preferences with option `1` before requesting recommendations.

### Setting preferences

- **Genres:** enter one or more genres separated by spaces, either by number or by name.
  - `1` Action · `2` Comedy · `3` Drama · `4` Horror · `5` Sci-Fi · `6` Romance
  - Example: `1 3` or `action drama`
  - Unrecognized entries are ignored with a message.
- **Runtime:** enter `1` (< 90 min), `2` (90–120 min), `3` (> 120 min), or `4` (no preference).

### Browsing recommendations

The list shows up to five shuffled matches. Enter:

- a movie's number (1–5) or its title (case-insensitive) to see its details
- `random` to see the details of a randomly chosen movie from all of your matches, including ones not shown in the list
- `back` to return to the welcome page

### Searching

Choose `4` from the welcome page, then enter a keyword. Matching movies are listed, and entering a number (1–5) opens that movie's details. Enter `1` at the search prompt to go back.

### Movie details

The details page lists all fields for the movie. Enter `1` to go back to the previous list, or `2` to hear the description read aloud.

## Project Structure

```
cs361MainProject/
├── movieApp.py                     # Main program: menus, filtering, display, microservice clients
├── Movie.py                        # Movie class (title, description, genres, runtime, content rating, votes)
├── search.py                       # Search microservice (port 5554)
├── shuffler.py                     # Shuffler microservice (port 5555)
├── randomNumber.py                 # Random number microservice (port 5558)
└── imdb_top_250_movies_clean.csv   # Dataset of the IMDb Top 250 movies
```

## Dataset

`imdb_top_250_movies_clean.csv` contains 250 movies with these columns:

`id`, `title`, `description`, `content_rating`, `budget`, `genres`, `runtime_minutes`, `num_votes`

The app uses all of these except `id` and `budget`.

## How It Works

1. `load_movies()` reads the CSV and builds a list of `Movie` objects.
2. `recomender()` keeps movies that share at least one selected genre, then applies the runtime filter.
3. `printList()` sends the matches to the shuffler service and lists the first five of the shuffled result.
4. `random` asks the random number service for an index into the shuffled matches.
5. `callSearch()` sends the full movie list and a keyword to the search service and rebuilds `Movie` objects from the results.
6. `audio()` sends a description to the text-to-speech service and plays the returned audio file.


## Author

Owen Badzinski

