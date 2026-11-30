class BankingError (Exception):
    pass
class AccountNotFoundError(BankingError):
    pass
class TransactionLimitExceededError(BankingError):
    pass
class InsufficientFundsError(BankingError):
    pass
class InvalidTransactionAmountError(BankingError):
    pass

def process_transaction(account,amount):
    if account is None:
        raise AccountNotFoundError("Account not found")
    required_fields={"account_id","balance","transaction_limit"}
    missing_fields=required_fields-account.keys()

    if missing_fields:
        raise AccountNotFoundError(
            f"Account data missing reqd fields: {', '.join(missing_fields)}"
        )

def process_transaction(account,amount):
    if not isinstance(amount,(int,float)):
        raise InvalidTransactionAmountError(
    "Amount must be a number"
    )
    if amount<=0:
        raise InvalidTransactionAmountError(
            "Amount must be greater than zero"
        )
    if amount>account["transaction_limit"]:
        raise TransactionLimitExceededError(
            f"Amount exceeds limit"
            f"{account['transaction_limit']}."
        )
    if amount>account["balance"]:
        raise InsufficientFundsError(
            f"Insufficient Funds, Available balance: {account['balance']}."
        )
    
    account["balance"]-=amount
    return account["balance"]

    # Example Usage
account = {
    "account_id": "ACC1001",
    "balance": 5000.0,
    "transaction_limit": 2000.0
}

transactions = [1000, 2500, 6000, -100]

for amount in transactions:
    try:
        new_balance = process_transaction(account, amount)
        print(f"Transaction successful. New balance: {new_balance}")

    except AccountNotFoundError as e:
        print(f"Account Error: {e}")

    except TransactionLimitExceededError as e:
        print(f"Limit Error: {e}")

    except InsufficientFundsError as e:
        print(f"Funds Error: {e}")

    except InvalidTransactionAmountError as e:
        print(f"Amount Error: {e}")

    except BankingError as e:
        print(f"Banking Error: {e}")