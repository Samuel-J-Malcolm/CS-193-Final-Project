import requests, json, datetime

# Credit to https://github.com/noahrinehart/purdue-dining-bitbar/blob/master/purduedining.12h.py for this code 
locations = ["Wiley", "Ford", "Hillenbrand","Earhart", "Windsor"] #The "real" dining halls, no on the go or restaurants
url = "http://api.hfs.purdue.edu/menus/v2/locations/"
header={"Accept":"application/json"}

def fetch_menu(location: str,delta: datetime.timedelta = datetime.timedelta()):
    time = datetime.datetime.now() + delta
    ftime = time.strftime("%m-%d-%Y")
    try:
        r =  requests.get(url+f"/{location}/{ftime}", headers=header)
        return r.json()
    except requests.ConnectionError:
        print("Failed to connect!")
def getCurrentData(timedelta = datetime.timedelta()):
    data = {}
    for location in locations:
        data[location] = fetch_menu(location,timedelta);
    with open("data/data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def parseData(foodFile,ratingsFile):
    foods = [] # a list of tuples, where each tuple is of the form (rating, name, id, dining court, station) (rating is first for easy sorting by rating)
    with open(ratingsFile, "r", encoding="utf-8") as f:
        ratings = json.load(f)
    with open(foodFile, "r", encoding="utf-8") as f:
        data = json.load(f)
        if data == None:
            return
        for location, locationData in data.items():
            try:
                meal = locationData["Meals"][0]["Stations"]
                for station in meal:
                    meals = station.get("Items",None)
                    for item in meals:
                        print(item)
                        id = item.get("ID",None)
                        name = item.get("Name",None)
                        if id == None or name == None:
                            continue
                        rating = ratings.get(id,3.1)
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
while (True):
    print("Purdue Dining Menu:\n1: look at today's food\n 2: Enter a date and time to check\n3: Rate the foods served today that you haven't rated\n4: exit")
    reply = ""
    foods = {}
    while(True): 
        reply = input()
        try:
            reply = int(reply)
            assert(reply % 1 == 0 and reply > 0 and reply <= 4)
            break
        except:
            print("Enter a valid input")
    if reply == 1:
        getCurrentData(datetime.timedelta(0))
        foods = parseData("data/data.json","data/ratings.json")
        printFoods(foods)
    if reply == 4: 
        break
            
    


