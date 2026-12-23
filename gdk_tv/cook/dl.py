
import requests,time,os
H={"User-Agent":"gdktv-bot/1.0 (cooking reels; contact via github saeedmalati)"}
B="/home/user/gdk/f/"
def url(t):
    for _ in range(8):
        r=requests.get("https://commons.wikimedia.org/w/api.php",params={"action":"query","format":"json","titles":t,"prop":"imageinfo","iiprop":"url"},headers=H)
        if r.status_code==200: return list(r.json()["query"]["pages"].values())[0]["imageinfo"][0]["url"].split("?")[0]
        time.sleep(60)
for t,o in (("File:Vivaldi - Four Seasons 3 Autumn mvt 1 Allegro - John Harrison violin.oga","m.oga"),("File:Amazing Falafel Shop in Tehran - IRAN Street Food - فلافل.webm","src.webm")):
    u=url(t)
    for _ in range(12):
        g=requests.get(u,headers=H,stream=True)
        if g.status_code==200:
            with open(B+o,"wb") as fh:
                for c in g.iter_content(1<<20): fh.write(c)
            break
        open(B+"dl.err","a").write(f"{o} {g.status_code}\n"); time.sleep(75)
