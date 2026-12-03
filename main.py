import json
import random
import string
import os


class Bank:
    database = "data.json"
    data = []

    # Reading JSON data safely
    if os.path.exists(database):
        try:
            with open(database, "r") as fs:
                content = fs.read().strip()
                if content:
                    data = json.loads(content)
                else:
                    data = []
        except json.JSONDecodeError:
            data = []
    else:
        data = []

    @classmethod
    def __update(cls):
        with open(cls.database, "w") as fs:
            fs.write(json.dumps(cls.data, indent=4))

    @classmethod
    def __generate_account(cls):
        while True:
            digit = random.choices(string.digits, k=3)
            alpha = random.choices(string.ascii_letters, k=2)
            special = random.choices("!@#$%^&*()_", k=1)

            all_chars = digit + alpha + special
            random.shuffle(all_chars)

            account = "".join(all_chars)

            if not any(i["accountNo"] == account for i in cls.data):
                return account

    def CreateAccount(self):
        info = {
            "name": input("Enter the name = "),
            "age": int(input("Enter your age = ")),
            "Phone": input("Enter the contact number = "),
            "email": input("Enter your email id = "),
            "pin": input("Enter the pin = "),
            "accountNo": Bank.__generate_account(),
            "balance": 0
        }

        if info["age"] < 18 or len(info["pin"]) != 4 or not info["pin"].isdigit():
            print("Bank account cannot be created")
            return

        print("Bank account has been created successfully")

        for keys, value in info.items():
            print(f"{keys} : {value}")

        Bank.data.append(info)
        Bank.__update()

    def DepositeMoney(self):
        accountno = input("Enter the account number = ")
        pin = input("Enter the pin = ")

        user = [i for i in Bank.data if i["accountNo"] == accountno and i["pin"] == pin]

        if not user:
            print("User does not exist")
        else:
            amount = int(input("Enter amount to be deposited = "))

            if amount > 10000 or amount <= 0:
                print("Invalid deposit amount")
            else:
                user[0]["balance"] += amount
                Bank.__update()
                print("Amount deposited successfully")

    def WithdrawMoney(self):
        accountno = input("Enter the account number = ")
        pin = input("Enter the pin = ")

        user = [i for i in Bank.data if i["accountNo"] == accountno and i["pin"] == pin]

        if not user:
            print("User does not exist")
        else:
            amount = int(input("Enter amount to withdraw = "))

            if amount <= 0:
                print("Invalid withdrawal amount")
            elif user[0]["balance"] < amount:
                print("Insufficient funds")
            else:
                user[0]["balance"] -= amount
                Bank.__update()
                print("Amount withdrawn successfully")

    def ShowDetails(self):
        accountno = input("Enter the account number = ")
        pin = input("Enter the pin = ")

        user = [i for i in Bank.data if i["accountNo"] == accountno and i["pin"] == pin]

        if not user:
            print("No such user exists")
        else:
            for key, value in user[0].items():
                if key != "pin":
                    print(f"{key} : {value}")

    def UpdateDetails(self):
        accountno = input("Enter the account number = ")
        pin = input("Enter the pin = ")

        user = [i for i in Bank.data if i["accountNo"] == accountno and i["pin"] == pin]

        if not user:
            print("No such user exists")
            return

        print("You cannot change your account number and balance")
        print("Fill the details for change or leave empty if no change")

        new_info = {
            "name": input("Enter your new name: "),
            "age": input("Enter your new age: "),
            "email": input("Enter your updated email: "),
            "pin": input("Enter your new PIN: "),
            "Phone": input("Enter your new contact: ")
        }

        for key in new_info:
            if new_info[key] == "":
                new_info[key] = user[0][key]

        if new_info["age"] != user[0]["age"]:
            new_info["age"] = int(new_info["age"])

        if new_info["age"] < 18:
            print("Age must be at least 18")
            return

        if new_info["pin"] != user[0]["pin"]:
            if len(new_info["pin"]) != 4 or not new_info["pin"].isdigit():
                print("PIN must contain exactly 4 digits")
                return

        new_info["accountNo"] = user[0]["accountNo"]
        new_info["balance"] = user[0]["balance"]

        user[0].update(new_info)

        Bank.__update()
        print("Details updated successfully")

    def DeleteUser(self):
        accountno = input("Enter the account number = ")
        pin = input("Enter the pin = ")

        user = [i for i in Bank.data if i["accountNo"] == accountno and i["pin"] == pin]

        if not user:
            print("No such user exists")
        else:
            check = input("Do you really want to delete your account (Y/N)? ")

            if check.lower() == "y":
                Bank.data.remove(user[0])
                Bank.__update()
                print("User account deleted successfully")
            else:
                print("Account deletion cancelled")


user = Bank()

while True:
    print("\n----- BANK MANAGEMENT SYSTEM -----")
    print("Press 1 for creating a new bank account")
    print("Press 2 for depositing amount")
    print("Press 3 for withdrawing the amount")
    print("Press 4 for showing details")
    print("Press 5 for updating records")
    print("Press 6 for deleting the records")
    print("Press 7 for exiting")

    try:
        choice = int(input("Enter your choice = "))

        if choice == 1:
            user.CreateAccount()

        elif choice == 2:
            user.DepositeMoney()

        elif choice == 3:
            user.WithdrawMoney()

        elif choice == 4:
            user.ShowDetails()

        elif choice == 5:
            user.UpdateDetails()

        elif choice == 6:
            user.DeleteUser()

        elif choice == 7:
            print("Thank you for using our banking system!")
            break

        else:
            print("Invalid choice")

    except ValueError:
        print("Please enter valid input")
