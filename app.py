from claims_service import *
from analytics import claims_summary, status_wise_counts, top_claims, flag_claims_less_than_recovery, dashboard_metrics
from pathlib import Path


while True:

    print("\n1 View Claims")
    print("2 Claims Summary")
    print("3 Filter Claims by Status")
    print("4 Add Claim")
    print("5 View Claim by ID")
    print("6 Update Claim Status")
    print("7 Delete Claim")
    print("8 Status-wise Counts")
    print("9 Top Claims")
    print("10 Duplicate policy id's")
    print("11 Flag claim < recovery")
    print("12 Search by customer name")
    print("13 Search by policy type")
    print("15 Update claim amounts")
    print("16 Soft delete claim")
    print("17 Restore claim")
    print("18 Bulk import from CSV")
    print("19 Bulk status update")
    print("20 Dashboard metrics")
    print("0 Exit")

    choice = input("Enter option: ")

    if choice == "1":
        get_all_claims()

    elif choice == "2":
        claims_summary()

    elif choice == "3":
        status = input("Enter status: ")
        get_claims_by_status(status)

    elif choice == "4":
        policy_id = int(input("Enter claim id: "))

        if claim_exists(policy_id):
            print("Claim ID already exists")
        else:
            customer_name = input("enter customer name:")
            policy_type = input("enter policy type:")
            premium = int(input("enter premium:"))
            claim_amount = int(input("enter claim amount:"))
            recovery_amount = int(input("enter recovery amount:"))
            claim_status = input("Enter status: ")

            add_claim(policy_id, customer_name, policy_type, premium, claim_amount, recovery_amount, claim_status)
            print("Claim added successfully")

    elif choice == "5":
        policy_id = int(input("Enter claim id: "))
        get_claim_by_id(policy_id)

    elif choice == "6":
        policy_id = int(input("Enter claim id: "))
        claim_status = input("Enter new status: ")
        update_claim_status(policy_id, claim_status)

    elif choice == "7":
        policy_id = int(input("Enter claim id: "))
        total = get_policy_id_count(policy_id)

        if total == 0:
            print("No claim found")
        elif total == 1:
            delete_claim(policy_id)
        else:
            print("Multiple claims found for this policy_id. Provide extra details.")
            show_claims_for_policy_id(policy_id)
            customer_name = input("Enter customer name: ")
            claim_status = input("Enter claim status: ")
            delete_claim_with_details(policy_id, customer_name, claim_status)

    elif choice == "8":
        status_wise_counts()

    elif choice == "9":
        limit = int(input("How many top claims to view: "))
        top_claims(limit)

    elif choice == "10":
        show_duplicate_policy_ids()

    elif choice == "11":
        flag_claims_less_than_recovery()

    elif choice == "12":
        customer_name = input("Enter customer name (full/partial): ")
        search_claims_by_customer_name(customer_name)

    elif choice == "13":
        policy_type = input("Enter policy type: ")
        search_claims_by_policy_type(policy_type)


    elif choice == "15":
        policy_id = int(input("Enter claim id: "))
        claim_amount = float(input("Enter new claim amount: "))
        recovery_amount = float(input("Enter new recovery amount: "))
        update_claim_amounts(policy_id, claim_amount, recovery_amount)

    elif choice == "16":
        policy_id = int(input("Enter claim id: "))
        soft_delete_claim(policy_id)

    elif choice == "17":
        policy_id = int(input("Enter claim id: "))
        restore_status = input("Enter restore status (Approved/Pending/Rejected): ")
        restore_claim(policy_id, restore_status)

    elif choice == "18":
        file_path = input("Enter CSV file path (default claims_report.csv): ").strip()
        if file_path == "":
            file_path = "claims_report.csv"

        if not Path(file_path).exists():
            fallback_file = "claims_repor.csv"
            if Path(fallback_file).exists():
                print(f"{file_path} not found. Using {fallback_file}.")
                file_path = fallback_file
            else:
                print(f"CSV file not found: {file_path}")
                continue

        bulk_import_claims_from_csv(file_path)

    elif choice == "19":
        ids_text = input("Enter policy IDs separated by comma: ").strip()
        policy_ids = [int(item.strip()) for item in ids_text.split(",") if item.strip() != ""]
        claim_status = input("Enter new status for all IDs: ")
        bulk_update_claim_status(policy_ids, claim_status)

    elif choice == "20":
        dashboard_metrics()

    elif choice == "0":
        print("Exiting...")
        break

    else:
        print("Invalid option")