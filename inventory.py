import os
import csv

# The file name now ends in .csv
file_name = "shop_data.csv"

def save_product(name, code, price):
    # If the file doesn't exist, we write the headers first
    file_exists = os.path.isfile(file_name)
    
    with open(file_name, "a", newline='') as file:
        writer = csv.writer(file)
        # Write headers if it's a new file
        if not file_exists:
            writer.writerow(["Product Name", "Barcode", "Price (UGX)"])
        # Write the actual data
        writer.writerow([name, code, price])
    print("\n--- Saved to CSV Successfully! ---")

print("--- Inventory System (Excel Ready) ---")

while True:
    print("\nOptions: [1] Add Product [2] View Inventory [3] Exit")
    choice = input("Select an option (1-3): ")

    if choice == '1':
        name = input("Enter Product Name: ")
        code = input("Enter Barcode Number: ")
        price = input("Enter Selling Price: ")
        save_product(name, code, price)
    
    elif choice == '2':
        print("\n--- Current Inventory ---")
        if os.path.exists(file_name):
            with open(file_name, "r") as file:
                print(file.read())
        else:
            print("No items found yet.")
            
    elif choice == '3':
        break
