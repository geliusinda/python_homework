# Task 2
import csv
import traceback

employees = {}

def read_employees():
    data = {}
    all_rows = []
    try:
        with open("../csv/employees.csv", "r", newline='') as file:
            reader = csv.reader(file)
            for i, row in enumerate(reader):
                if i == 0:
                    data["fields"] = row
                else:
                    all_rows.append(row)
        data["rows"] = all_rows
    except Exception as e:
        trace = traceback.extract_tb(e.__traceback__)
        formatted = [f"File: {t.filename}, Line: {t.lineno}, Function: {t.name}, Code: {t.line}" for t in trace]
        print(f"Exception type: {type(e).__name__}")
        if str(e):
            print(f"Exception message: {e}")
        print(f"Stack trace: {formatted}")
        exit(1)
    return data

employees = read_employees()
print(employees)

# Task 3
def column_index(column_name):
    try:
        return employees["fields"].index(column_name)
    except ValueError:
        print(f"Column '{column_name}' not found.")
        return -1

employee_id_column = column_index("employee_id")
print("employee_id column index:", employee_id_column)

# Task 4
def first_name(row_number):
    try:
        col = column_index("first_name")
        row = employees["rows"][row_number]
        return row[col]
    except IndexError:
        print(f"Row {row_number} is out of range.")
    except Exception as e:
        print(f"Something went wrong: {e}")


# Task 5
def employee_find(employee_id):
    def employee_match(row):
        return int(row[employee_id_column]) == employee_id

    matches = list(filter(employee_match, employees["rows"]))
    return matches

# Task 6
def employee_find_2(employee_id):
    matches = list(filter(lambda row: int(row[employee_id_column]) == employee_id, employees["rows"]))
    return matches

# Task 7
def sort_by_last_name():
    try:
        last_name_col = column_index("last_name")
        employees["rows"].sort(key=lambda row: row[last_name_col])
        return employees["rows"]
    except Exception as e:
        print(f"Something went wrong while sorting: {e}")

# Task 8
def employee_dict(row):
    try:
        headers = employees["fields"]
        return {headers[i]: row[i] for i in range(len(headers)) if i != employee_id_column}
    except Exception as e:
        print(f"Failed to convert employee row to dict: {e}")


# Task 9
def all_employees_dict():
    try:
        result = {}
        for row in employees["rows"]:
            emp_id = row[employee_id_column]
            result[emp_id] = employee_dict(row)
        return result
    except Exception as e:
        print(f"Error creating full employees dictionary: {e}")

# Task 10
import os

def get_this_value():
    try:
        return os.getenv("THISVALUE")
    except Exception as e:
        print(f"Error accessing environment variable: {e}")

# Task 11
import custom_module

def set_that_secret(new_secret):
    try:
        custom_module.set_secret(new_secret)
    except Exception as e:
        print(f"Error setting custom secret: {e}")


# Task 12
def read_minutes():
    try:
        def read_file(path):
            with open(path, newline='', encoding='utf-8') as file:
                reader = csv.reader(file)
                fields = next(reader)
                rows = [tuple(row) for row in reader]
                return {"fields": fields, "rows": rows}
        minutes1 = read_file("../csv/minutes1.csv")
        minutes2 = read_file("../csv/minutes2.csv")
        return minutes1, minutes2
    except Exception as e:
        print(f"Error reading minutes files: {e}")

minutes1, minutes2 = read_minutes()


# Task 13
def create_minutes_set():
    try:
        set1 = set(minutes1["rows"])
        set2 = set(minutes2["rows"])
        return set1.union(set2)
    except Exception as e:
        print(f"Error creating union of minutes sets: {e}")
minutes_set = create_minutes_set()



# Task 14
from datetime import datetime

def create_minutes_list():
    try:
        return list(map(lambda x: (x[0], datetime.strptime(x[1], "%B %d, %Y")), minutes_set))
    except Exception as e:
        print(f"Error converting minutes to datetime: {e}")
minutes_list = create_minutes_list()

# Task 15
def write_sorted_list():
    try:
        sorted_minutes = sorted(minutes_list, key=lambda x: x[1])
        formatted = list(map(lambda x: (x[0], x[1].strftime("%B %d, %Y")), sorted_minutes))
        with open("minutes.csv", "w", newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(minutes1["fields"])
            writer.writerows(formatted)
        return formatted
    except Exception as e:
        print(f"Error writing sorted minutes: {e}")
