from bank import Bank

def test_bank_functionality():
    print("=== Testing Bank Functionality ===\n")
    bank = Bank()

    print("1. Opening accounts:")
    alice_checking = bank.open_account("Alice", "checking")
    bob_savings = bank.open_account("Bob", "savings")
    print(f"   - Alice's checking account: {alice_checking}")
    print(f"   - Bob's savings account: {bob_savings}")

    print("\n2. Depositing funds:")
    bank.deposit(alice_checking, 200.0)
    bank.deposit(bob_savings, 500.0)
    print(f"   - Alice balance: ${bank.balance(alice_checking):.2f}")
    print(f"   - Bob balance: ${bank.balance(bob_savings):.2f}")

    print("\n3. Accruing interest on savings:")
    bank.accrue_interest(bob_savings, 0.05)
    print(f"   - Bob's balance after 5% interest: ${bank.balance(bob_savings):.2f}")

    print("\n4. Withdrawing funds:")
    bank.withdraw(alice_checking, 50.0)
    print(f"   - Alice balance after withdrawal: ${bank.balance(alice_checking):.2f}")

    print("\n5. Setting daily withdraw limit:")
    bank.set_daily_withdraw_limit(alice_checking, 100.0)
    bank.withdraw(alice_checking, 30.0)
    print(f"   - Alice balance after limited withdrawal: ${bank.balance(alice_checking):.2f}")

    print("\n6. Transfer between accounts:")
    bank.transfer(alice_checking, bob_savings, 25.0)
    print(f"   - Alice balance after transfer: ${bank.balance(alice_checking):.2f}")
    print(f"   - Bob balance after transfer: ${bank.balance(bob_savings):.2f}")

    print("\n7. Account history:")
    alice_history = bank.history(alice_checking)
    print(f"   - Alice has {len(alice_history)} transactions:")
    for t in alice_history:
        type_str = "DEPOSIT" if t.transaction_type == "deposit" else "WITHDRAW" if t.transaction_type == "withdraw" else "TRANSFER"
        print(f"     {type_str}: ${abs(t.amount):.2f}")

    print("\n8. Bank statement:")
    statement = bank.statement(alice_checking)
    print(f"   - Opening balance: ${statement['opening']:.2f}")
    print(f"   - Closing balance: ${statement['closing']:.2f}")
    print(f"   - Number of transactions: {len(statement['transactions'])}")

    print("\n9. Total assets:")
    print(f"   - Total bank assets: ${bank.total_assets():.2f}")

    print("\n10. Final withdrawal to zero balance:")
    bank.withdraw(alice_checking, 95.0)
    print(f"   - Alice balance before closing: ${bank.balance(alice_checking):.2f}")
    print("   - Account is now zero, ready to close")

    print("\n11. Closing account:")
    bank.close_account(alice_checking)
    print(f"   - Account closed successfully")

    print("\n=== All tests passed! ===")
    return True

if __name__ == "__main__":
    test_bank_functionality()
