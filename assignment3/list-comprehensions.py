#Task3
import csv

csv_file_path = "assignment3/dirty_data.csv"

with open(csv_file_path, newline='', encoding='utf-8') as csvfile:
    reader = csv.reader(csvfile)
    data = list(reader)

header = data[0]
rows = data[1:]

name_department_list = [
    f"{row[0].strip()} {row[4].strip()}" for row in rows if row[0] and row[4]
]
print("List Name  + Department:", name_department_list)

names_with_e = [name for name in name_department_list if 'e' in name.lower()]
print("Names with the letter 'e' in the name:", names_with_e)