import csv
from datetime import date, timedelta

# fine for each item
fine_rates = {
    "football": 150,
    "basketball": 100,
    "volleyball": 50,
    "padel racquet": 500,
    "padel ball": 50,
    "badminton raquet": 250,
    "shuttle": 60,
    "lawn tennis racquet": 400,
    "lawn tennis ball": 60,
    "table tennis racquet": 350,
    "table tennis ball": 50
}


def create_files():
    # make the files if they are not there
    try:
        f = open("equipment.csv", "r")
        f.close()
    except:
        f = open("equipment.csv", "w", newline="")
        w = csv.writer(f)
        w.writerow(["item", "number", "condition"])
        f.close()

    try:
        f = open("issues.csv", "r")
        f.close()
    except:
        f = open("issues.csv", "w", newline="")
        w = csv.writer(f)
        w.writerow(["issue_id", "name", "id", "item", "quantity",
                    "issue_date", "due_date", "return_date", "status", "fine"])
        f.close()

    try:
        f = open("damage.csv", "r")
        f.close()
    except:
        f = open("damage.csv", "w", newline="")
        w = csv.writer(f)
        w.writerow(["name", "id", "item", "quantity", "fine"])
        f.close()


def read_equipment():
    f = open("equipment.csv", "r")
    r = csv.reader(f)
    data = list(r)
    f.close()
    return data[1:]   # remove heading


def save_equipment(data):
    f = open("equipment.csv", "w", newline="")
    w = csv.writer(f)
    w.writerow(["item", "number", "condition"])
    for row in data:
        w.writerow(row)
    f.close()


def update_stock(item, number):
    data = read_equipment()

    for row in data:
        if row[0] == item:
            new_number = int(row[1]) + number
            if new_number < 0:
                return False
            row[1] = str(new_number)
            save_equipment(data)
            return True

    return False


def add_equipment():
    name = input("Name: ")
    id = input("Enrollment No.: ")
    m = int(input("How many types of equipment do you want to add? "))

    for i in range(m):
        item = input("Equipment name: ").lower()
        number = int(input("Number of equipment: "))

        if number <= 0:
            print("Enter a valid number.")
            continue

        # if item is already there just increase the number
        if update_stock(item, number) == True:
            print("Equipment added successfully!")
        else:
            data = read_equipment()
            data.append([item, str(number), "Good"])
            save_equipment(data)
            print("Equipment added successfully!")

    print("Added by:", name, id)


def view_equipment():
    data = read_equipment()
    print("\n--- Equipment Availability ---")
    for row in data:
        print(row[0], "| Available:", row[1], "| Condition:", row[2])


def update_equipment():
    item = input("Equipment name: ").lower()
    number = int(input("New quantity: "))

    if number < 0:
        print("Invalid quantity.")
        return

    data = read_equipment()
    found = False

    for row in data:
        if row[0] == item:
            row[1] = str(number)
            found = True

    if found == True:
        save_equipment(data)
        print("Updated successfully!")
    else:
        print("Equipment not found.")


def issue_equipment():
    name = input("Name: ")
    id = input("Enrollment No.: ")

    view_equipment()

    item = input("Equipment to issue: ").lower()
    quantity = int(input("Number of items: "))

    if quantity <= 0:
        print("Invalid quantity.")
        return

    if update_stock(item, -quantity) == False:
        print("Equipment not found or not enough stock.")
        return

    issue_date = date.today()
    due_date = issue_date + timedelta(days=5)   # 5 days to return

    # count the old records to make new issue id
    f = open("issues.csv", "r")
    r = csv.reader(f)
    old = list(r)
    f.close()

    today = str(date.today())       # 2026-11-28
    today = today.replace("-", "")  # 20261128
    issue_id = today + str(len(old))

    f = open("issues.csv", "a", newline="")
    w = csv.writer(f)
    w.writerow([issue_id, name, id, item, quantity,
                str(issue_date), str(due_date), "", "Issued", 0])
    f.close()

    print("Equipment issued successfully!")
    print("Issue ID:", issue_id)
    print("Due Date:", due_date)


def damaged_equipment():
    name = input("Name: ")
    id = input("Enrollment No.: ")

    view_equipment()

    item = input("Damaged equipment: ").lower()
    quantity = int(input("Number of damaged items: "))

    if quantity <= 0:
        print("Invalid quantity.")
        return

    if update_stock(item, -quantity) == False:
        print("Equipment not found or not enough stock.")
        return

    # if item is not in fine list then fine is 100
    if item in fine_rates:
        rate = fine_rates[item]
    else:
        rate = 100
    fine = rate * quantity

    # make condition damaged
    data = read_equipment()
    for row in data:
        if row[0] == item:
            row[2] = "Damaged"
    save_equipment(data)

    f = open("damage.csv", "a", newline="")
    w = csv.writer(f)
    w.writerow([name, id, item, quantity, fine])
    f.close()

    print("Equipment marked as damaged.")
    print("Fine: Rs.", fine)


def past_records():
    id = input("Enter Enrollment No.: ")
    found = False

    f = open("issues.csv", "r")
    r = csv.reader(f)
    records = list(r)
    f.close()

    for row in records[1:]:
        if row[2] == id:
            found = True
            print("\n----------------------")
            print("Name:", row[1])
            print("Equipment:", row[3])
            print("Quantity:", row[4])
            print("Issue ID:", row[0])
            print("Issue Date:", row[5])
            print("Due Date:", row[6])
            print("Return Date:", row[7])
            print("Status:", row[8])
            print("Fine: Rs.", row[9])

    if found == False:
        print("No previous records found.")


def equipment_condition():
    data = read_equipment()
    print("\n--- Equipment Condition ---")
    for row in data:
        print("Equipment:", row[0])
        print("Available:", row[1])
        print("Condition:", row[2])
        print("----------------------")


def return_equipment():
    issue_id = input("Enter Issue ID: ").strip()

    f = open("issues.csv", "r")
    r = csv.reader(f)
    records = list(r)
    f.close()

    found = False

    for row in records[1:]:
        if row[0] == issue_id and row[8] == "Issued":
            found = True

            return_date = date.today()

            # due date is like 2026-11-28 so split it
            parts = row[6].split("-")
            year = int(parts[0])
            month = int(parts[1])
            day = int(parts[2])
            due_date = date(year, month, day)

            late_days = (return_date - due_date).days
            if late_days < 0:
                late_days = 0

            fine = late_days * 10    # Rs.10 for each late day

            row[7] = str(return_date)
            row[8] = "Returned"
            row[9] = str(fine)

            # add the items back to stock
            update_stock(row[3], int(row[4]))

            print("Equipment returned successfully!")
            print("Late days:", late_days)
            print("Fine: Rs.", fine)

    if found == False:
        # check if the id is there but status is not Issued
        exists = False
        for row in records[1:]:
            if row[0] == issue_id:
                exists = True
                print("This issue is already marked as", row[8], "so it cannot be returned.")
        if exists == False:
            print("Issue ID not found. Check issues.csv for the correct ID.")
        return

    f = open("issues.csv", "w", newline="")
    w = csv.writer(f)
    for row in records:
        w.writerow(row)
    f.close()


def lost_equipment():
    issue_id = input("Enter Issue ID: ")

    f = open("issues.csv", "r")
    r = csv.reader(f)
    records = list(r)
    f.close()

    found = False

    for row in records[1:]:
        if row[0] == issue_id and row[8] == "Issued":
            found = True

            item = row[3]
            quantity = int(row[4])

            # if item is not in fine list then fine is 100
            if item in fine_rates:
                rate = fine_rates[item]
            else:
                rate = 100
            fine = rate * quantity

            row[8] = "Lost"
            row[7] = str(date.today())
            row[9] = str(fine)

            print("Equipment marked as Lost.")
            print("Fine: Rs.", fine)

    if found == False:
        print("Invalid Issue ID or already returned.")
        return

    f = open("issues.csv", "w", newline="")
    w = csv.writer(f)
    for row in records:
        w.writerow(row)
    f.close()


create_files()

while True:
    print("\n===== SPORTS EQUIPMENT MANAGEMENT SYSTEM =====")
    print("1. Add Equipment")
    print("2. View Equipment Availability")
    print("3. Update Equipment")
    print("4. Issue Equipment")
    print("5. Damaged Equipment and Fine")
    print("6. Previous Records")
    print("7. Equipment Condition")
    print("8. Return Equipment")
    print("9. Lost Equipment and Fine")

    try:
        n = int(input("Enter your choice: "))

        if n == 1:
            add_equipment()
        elif n == 2:
            view_equipment()
        elif n == 3:
            update_equipment()
        elif n == 4:
            issue_equipment()
        elif n == 5:
            damaged_equipment()
        elif n == 6:
            past_records()
        elif n == 7:
            equipment_condition()
        elif n == 8:
            return_equipment()
        elif n == 9:
            lost_equipment()
        else:
            print("Invalid choice.")

    except ValueError:
        print("Please enter a valid number.")







