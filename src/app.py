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
                        foods.append((rating,location,name,id))
            except:
                pass
    foods.sort(reverse=True)
    print(foods, sep='\n')

#end credit 
if (True):
    getCurrentData(datetime.timedelta(0))
    parseData("data/data.json","data/ratings.json")
    


