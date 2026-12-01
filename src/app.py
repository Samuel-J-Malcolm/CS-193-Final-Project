import requests, json
from datetime import datetime
import datetime as dt
import os

# Credit to https://github.com/noahrinehart/purdue-dining-bitbar/blob/master/purduedining.12h.py for this code 
locations = ["Wiley", "Ford", "Hillenbrand","Earhart", "Windsor"] #The "real" dining halls, no on the go or restaurants
url = "http://api.hfs.purdue.edu/menus/v2/locations/"
header={"Accept":"application/json"}

def fetch_menu(location: str,time: datetime = datetime.now()):
    try:
        r =  requests.get(url+f"/{location}/{time.strftime("%m-%d-%Y")}", headers=header)
        return r.json()
    except requests.ConnectionError:
        print("Failed to connect!")
def getCurrentData(time: datetime = datetime.now()):
    data = {}
    for location in locations:
        data[location] = fetch_menu(location,time);
    with open("data/data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
def parseData(foodFile,ratingsFile,time):
    foods = [] # a list of tuples, where each tuple is of the form (rating, name, id, dining court, station) (rating is first for easy sorting by rating)
    with open(ratingsFile, "r", encoding="utf-8") as f:
        ratings = json.load(f)
    with open(foodFile, "r", encoding="utf-8") as f:
        data = json.load(f)
        if data == None:
            return
        for location, locationData in data.items():
            try:
                for currentMeal in locationData["Meals"]:
                    start = datetime.strptime(currentMeal["Hours"]["StartTime"], "%H:%M:%S").time()
                    end = datetime.strptime(currentMeal["Hours"]["EndTime"], "%H:%M:%S").time()
                    if start <= time < end:
                        meal = currentMeal["Stations"]
                        break
                if meal is None:
                    continue
                for station in meal:
                    meals = station.get("Items",None)
                    for item in meals:
                        id = item.get("ID",None)
                        name = item.get("Name",None)
                        if id == None or name == None:
                            continue
                        rating = ratings.get(id,3)
                        foods.append((rating,name,id,location,station.get("Name","Unknown")))
            except:
                pass
    foods.sort(reverse=True)
    return foods
def printFoods(foods):
    print(f"{'Name':<35} | {'Dining Court':^35} | {'Station':<35} | {'rating': <10}")
    for rating, name, id, court, station in foods:
        print(f"{name:<35} | {court:^35} | {station:<35} | {rating: <10}")
#end credit
global foods 
foods = {}
print("Input your username")
username = input()
ratingsFile = f"data/ratings_{username}.json"
if not os.path.exists(ratingsFile):
    with open(ratingsFile, "w", encoding="utf-8") as f:
        json.dump({}, f, indent=4)
while (True):
    print("Purdue Dining Menu:\n1: look at today's food\n2: Enter a date and time to check\n3: Rate the foods that you haven't rated yet\n4: exit")
    reply = ""
    while(True): 
        reply = input()
        try:
            reply = int(reply)
            assert(reply % 1 == 0 and reply > 0 and reply <= 4)
            break
        except:
            print("Enter a valid input")
    if reply == 1:
        getCurrentData()
        foods = parseData("data/data.json",f"data/ratings_{username}.json",datetime.today().time())
        printFoods(foods)
    if reply == 2:
        print("Enter the date in the form MM/DD/YY")
        date = ""
        time = ""
        while True:
            try:
                in1 = input().strip()
                date = datetime.strptime(in1,"%m/%d/%y").date()
                break
            except:
                print("Invalid input, please try again")
        print("Enter the time in the form HH:MM in 24 hour time")
        while True:
            try:
                time = datetime.strptime(input(),"%H:%M").time()
                break
            except ValueError:
                print()
        getCurrentData(datetime.combine(date,time))
        foods = parseData("data/data.json",f"data/ratings_{username}.json",time)
        printFoods(foods)
    if reply == 3:
        with open(f"data/ratings_{username}.json", "r", encoding="utf-8") as f:
            ratings = json.load(f)
        rating = ""
        for rating, name, id, court, station in foods:
            if(ratings.get(id,3) != 3 or rating != 3):
                continue
            while True:
                print("Rate "+name + " (3 or blank leaves it unrated, END stops the rating)")
                rating = input()
                if (rating == ""):
                    ratings[id] = 3
                    break
                elif (rating == "END"):
                    break
                try:
                    rating = float(rating)
                    ratings[id] = rating
                    break
                except:
                    print("Invalid input, please try again")
            if rating == "END":
                break
        if(len(foods) == 0):
            print("First look at a date with food, then rate")
        with open(f"data/ratings_{username}.json", "w", encoding="utf-8") as f:
            json.dump(ratings, f, indent=4)
    if reply == 4: 
        break