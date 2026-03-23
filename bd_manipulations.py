import sqlite3
from pathlib import Path

connect = sqlite3.connect('mytelebotdata.db', check_same_thread=False)
cur = connect.cursor()

def convert_to_binary_data(filename):
    with open(filename, 'rb') as file:
        blob_data = file.read()
    return blob_data

#поменять название папки на своё
images_folder = "images"
images_path = Path(images_folder)

image_extensions = ['.png', '.jpg', '.jpeg']

image_files = []

#загружаем все файлы из папки в переменную
for ext in image_extensions:
    image_files.extend(images_path.glob(f"*{ext}"))
    image_files.extend(images_path.glob(f"*{ext.upper()}"))

for image_file in image_files:
    file_id = int(image_file.stem) #имя файла без расширения
    print(image_file.stem)

    image_data = convert_to_binary_data(image_file)
    print(image_data)
    if image_data:
        cur.execute("UPDATE Vocabulary SET picture = ? WHERE id = ?", (image_data, file_id))

connect.commit()
# cur.execute("DROP TABLE  Vocabulary")
# cur.execute('''CREATE TABLE IF NOT EXISTS Vocabulary(id INTEGER PRIMARY KEY AUTOINCREMENT, russian TEXT, english TEXT, transcription TEXT, verbday TEXT, picture BLOB)''')
# cur.execute('''CREATE TABLE IF NOT EXISTS Account(id INTEGER PRIMARY KEY AUTOINCREMENT, nick TEXT, password TEXT, status TEXT)''')
# cur.execute('''INSERT INTO Vocabulary (russian, english, transcription, verbday, picture) VALUES
# ('дом', 'house', '[haʊs]', 'I live in a big house.', NULL),
# ('кот', 'cat', '[kæt]', 'The black cat is sleeping on the sofa.', NULL),
# ('собака', 'dog', '[dɒɡ]', 'My dog loves to play in the park.', NULL),
# ('солнце', 'sun', '[sʌn]', 'The sun is shining brightly today.', NULL),
# ('вода', 'water', '[ˈwɔːtər]', 'Please bring me a glass of water.', NULL),
# ('огонь', 'fire', '[ˈfaɪər]', 'We gathered around the fire to keep warm.', NULL),
# ('дерево', 'tree', '[triː]', 'The old tree in our garden is over 100 years old.', NULL),
# ('книга', 'book', '[bʊk]', 'This is the best book I have ever read.', NULL),
# ('ручка', 'pen', '[pen]', 'Can I borrow your pen to sign this document?', NULL),
# ('стол', 'table', '[ˈteɪbl]', 'We need to set the table for dinner.', NULL),
# ('стул', 'chair', '[tʃeər]', 'Please take a chair and join us.', NULL),
# ('окно', 'window', '[ˈwɪndəʊ]', 'She opened the window to let fresh air in.', NULL),
# ('дверь', 'door', '[dɔːr]', 'Please close the door behind you.', NULL),
# ('город', 'city', '[ˈsɪti]', 'New York is a busy city that never sleeps.', NULL),
# ('машина', 'car', '[kɑːr]', 'He drives his car to work every day.', NULL),
# ('яблоко', 'apple', '[ˈæpl]', 'An apple a day keeps the doctor away.', NULL),
# ('хлеб', 'bread', '[bred]', 'I bought fresh bread from the bakery.', NULL),
# ('молоко', 'milk', '[mɪlk]', 'Children need to drink milk for strong bones.', NULL),
# ('работа', 'work', '[wɜːrk]', 'I have a lot of work to finish by tomorrow.', NULL),
# ('деньги', 'money', '[ˈmʌni]', 'She is saving money for her vacation.', NULL),
# ('время', 'time', '[taɪm]', 'Time flies when you are having fun.', NULL),
# ('человек', 'person', '[ˈpɜːrsn]', 'He is a very kind and helpful person.', NULL),
# ('женщина', 'woman', '[ˈwʊmən]', 'The woman in the red dress is my teacher.', NULL),
# ('мужчина', 'man', '[mæn]', 'The man at the reception will help you.', NULL),
# ('ребенок', 'child', '[tʃaɪld]', 'Every child deserves a good education.', NULL),
# ('школа', 'school', '[skuːl]', 'My children go to school by bus.', NULL),
# ('учитель', 'teacher', '[ˈtiːtʃər]', 'Our teacher explains difficult topics very clearly.', NULL),
# ('студент', 'student', '[ˈstuːdnt]', 'The student is preparing for the final exam.', NULL),
# ('компьютер', 'computer', '[kəmˈpjuːtər]', 'I use my computer for work and entertainment.', NULL),
# ('телефон', 'phone', '[fəʊn]', 'She answered the phone on the first ring.', NULL);''')
# connect.commit()
