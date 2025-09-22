import requests

url = "http://140.115.54.90:8080/musetalk/generate"

files = {
    "face": open("./img/Kimdodo_512.png", "rb"),
    "audio": open("./response2.wav", "rb"),
}

data = {
    "outfile_name": "file1.mp4"
}

files2 = {
    "face": open("./img/Kimdodo_512.png", "rb"),
    "audio": open("./response2.wav", "rb"),
}

data2 = {
    "outfile_name": "file2.mp4"
}

response = requests.post(url, files=files, data=data)
response2 = requests.post(url, files=files2, data=data2)

# 把回傳的二進位檔案存起來
with open("./video/file1.mp4", "wb") as f:
    f.write(response.content)
    
with open("./video/file2.mp4", "wb") as f:
    f.write(response2.content)

# 關閉檔案
files["face"].close()
files["audio"].close()

files2["face"].close()
files2["audio"].close()


