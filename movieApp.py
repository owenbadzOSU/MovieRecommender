
import csv
import Movie
import ast
import os
import zmq
from playsound3 import playsound
import json


def movieApp(interest, runtime):

    movies = load_movies("imdb_top_250_movies_clean.csv")
    print("===================================")
    print("       MOVIE RECOMMENDER APP")
    print("===================================\n")
    print("WELCOME!\n")
    print("This application is design to help you find new movies to watch based on your interests!\n")
    print("Enter 1 to select what type of movies you are interested in\n")
    print("Enter 2 to get a list of movies\n")
    print("Enter 3 to see instructions for how to use this app\n")
    print("Enter 4 to search through the collection of movies\n")
    print("Note: If this is you first time using this app, you have to enter 1 to select what type of movies you are interested in first or else the app will not recomend you movies\n")

    a = True
    while a:

        answer = input("Enter your choice: ")

        if answer == "1":
            a = False
            interests()
        elif answer == "2":
            a = False
            if interest == 0:
                error()
            
            recomender(interest, runtime, movies)
        elif answer == "3":
            a = False
            instructions(interest, runtime)
        elif answer == "4":
            a = False
            search(interest, runtime, movies)
        else:
            print("Did not enter a valid option, try again\n")


def search(interest, runtime, movies):
    print("===================================")
    print("          MOVIE SEARCH")
    print("===================================\n")
    while True:
        answer = input("Enter in any keywords to get results or 1 to go back to the home page: \n")
        if answer == "1":
            movieApp(interest, runtime)
        else:
            result = callSearch(answer, movies)

            if len(result) == 0:
                print("There were no movies based on your preferences.")
                
            for i in range(len(result)):
                print(f"{i + 1}. {result[i].title}")
            
            answer2 = input("Enter the number to see the movie details: \n")
            
            if answer2.isdigit() and 1 <= int(answer2) <= min(5, len(result)):
                index = int(answer2) - 1
                details(interest, runtime, result[index], result, True)
                return

def callSearch(keywords, movies):
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    socket.connect("tcp://localhost:5554")
    data = {
        "action": "search",
        "keyword": keywords,
        "deck": [movie.__dict__ for movie in movies]
    }

    socket.send_json(data)
    received = socket.recv_json()

    results = received["results"]

    return [Movie.Movie(**m) for m in results]


def recomender(interest, runtime, movies):
    iMovies = []
    for movie in movies:
        if set(movie.genres) & set(interest):
            iMovies.append(movie)

    recMovies = []

    for movie in iMovies:
        
        if runtime == 1:
            if movie.runtime < 90:
                recMovies.append(movie)
        elif runtime == 2:
            if movie.runtime > 90 and movie.runtime < 120:
                recMovies.append(movie)
        elif runtime == 3:
            if movie.runtime > 120:
                recMovies.append(movie)
        else:
            recMovies.append(movie)
        
    printList(interest, runtime, recMovies)



def printList(interest, runtime, recMovies):

    print("===================================")
    print("       MOVIE RECOMMENDATIONS")
    print("===================================\n")

    print("Based on your interests, here are some movies you might want to watch:\n")

    if len(recMovies) == 0:
        print("There were no movies based on your preferences.")
        return

    srecMovies = shuffler(recMovies)

    for i in range(min(5, len(srecMovies))):
        print(f"{i + 1}. {srecMovies[i].title}")

    print("\nEnter number or title, or 'back', or 'random'\n")

    while True:
        answer = input("Input: ")

        if answer.lower() == "back":
            movieApp(interest, runtime)
            return
        
        if answer.lower() == "random":
            number = random(len(srecMovies))
            index = number - 1
            details(interest, runtime, srecMovies[index], srecMovies, False)
            return

        elif any(movie.title.lower() == answer.lower() for movie in srecMovies):
            selected = next(
                movie for movie in srecMovies
                if movie.title.lower() == answer.lower()
            )
            details(interest, runtime, selected, srecMovies, False)
            return

        elif answer.isdigit() and 1 <= int(answer) <= min(5, len(srecMovies)):
            index = int(answer) - 1
            details(interest, runtime, srecMovies[index], srecMovies, False)
            return

        else:
            print("Invalid input, try again")

def details(interest, runtime, movie, recMovies, fsearch):
    print("===================================")
    print("          MOVIE DETAILS")
    print("===================================\n")

    for key, value in movie.__dict__.items():
        print(key, ":", value)

    
    while True:
        print("\n")
        print("Enter 1 to go back to the movie list or 2 to have a audio of the description")
        answer = input("Input: ")
        if answer == "1":
            if fsearch == True:
                search(interest, runtime, recMovies)
            else:
                printList(interest, runtime, recMovies)
        else:
            audio(movie.description)

        
def audio(message):  
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    socket.connect("tcp://localhost:5556")
    data = {
        "text": message,
        "voice": "male"
    }

    socket.send_json(data)
    received = socket.recv_json()
    audio_path = received["file_path"]
    playsound(audio_path)
    return







def error():
    print("===================================")
    print("       MOVIE RECOMMENDER APP")
    print("===================================\n")
    print("!!! You did not enter in what type of movies you are interested in !!!\n")
    answer = input("Enter any key to go back to the home page: ")
    movieApp(0,0)
    return
    


def interests():
    print("===================================")
    print("        INTEREST SELECTION ")
    print("===================================\n")
    print("Select the genres that you are interested in\n")
    print("1. Action")
    print("2. Comedy")
    print("3. Drama")
    print("4. Horror")
    print("5. Scfi")
    print("6. Romance\n")
    print("Select a genre by entering in the number. To select multiple genres have it seperated by a space.\n\n")
    

    print("===================================")
    print("        RUNTIME PREFERENCE ")
    print("===================================\n")
    print("Select your ideal runtime:\n")
    print("1. < 90 minutes")
    print("2. 90-120 minutes")
    print("3. > 120 minutes")
    print("4. No preference\n")
    print("Type the number of your choice")
    print("Note: choosing a runtime filter may limit the number of results\n")
    answer1 = input("Interests Input: ").lower().split()
    answer2 = input("Runtime Input: ")

    genre_map = {
        "1": "Action",
        "2": "Comedy",
        "3": "Drama",
        "4": "Horror",
        "5": "Sci-Fi",
        "6": "Romance"
    }

    valid_genres = {
        "action": "Action",
        "comedy": "Comedy",
        "drama": "Drama",
        "horror": "Horror",
        "sci-fi": "Sci-Fi",
        "scifi": "Sci-Fi", 
        "romance": "Romance"
    }

    selected = []

    for choice in answer1:
        if choice in genre_map:
            selected.append(genre_map[choice])
        elif choice in valid_genres:
            selected.append(valid_genres[choice])
        else:
            print(f"Ignored invalid genre: {choice}")

    
    selected = list(set(selected))


    movieApp(selected, int(answer2))
    return



def instructions(interest, runtime):
    print("===================================")
    print("          INSTRUCTIONS")
    print("===================================\n")
    print("TO DO:\n")
    print("1. Go to the interests section")
    print("2. Enter in what genres you are interested in and your ideal runtime")
    print("3. Go to the movie recomender section to get a list of movies")
    print("4. Select a movie that you are intrested in to get more details about it")
    print("Note: Feel free to edit your interests and runtime to get a new selection of movies!\n")
    print("Press any key to go back to the welcome page\n")
    answer = input("Enter your selection here: ")
    movieApp(interest, runtime)
    return









def load_movies(file_path):
    movies = []

    with open(file_path, newline='' ,encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            movie = Movie.Movie(
                title=row.get("title"),
                description=row.get("description"),
                genres=ast.literal_eval(row.get("genres")),
                runtime=int(row.get("runtime_minutes", 0)),
                content_rating=row.get("content_rating"),
                num_votes=int(row.get("num_votes", 0))
            )

            movies.append(movie)

    return movies



def shuffler(recMovies):

    context = zmq.Context()

    socket = context.socket(zmq.REQ)
    socket.connect("tcp://localhost:5555")

    data = {
        "action": "shuffle",
        "deck": [movie.__dict__ for movie in recMovies]
    }

    socket.send_json(data)
    response = socket.recv_json()

    if response.get("status") != "success":
        raise Exception(f"Microservice failed: {response}")

    shuffled = response["shuffled_deck"]

    return [Movie.Movie(**m) for m in shuffled]


def random(length):
    context = zmq.Context()

    socket = context.socket(zmq.REQ)
    socket.connect("tcp://localhost:5558")

    data = {
        "min": 0,
        "max": length
    }

    socket.send_json(data)
    response = socket.recv_json()
    return response["number"]

movieApp(0,0)
