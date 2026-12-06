import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned payment data
payments = pd.read_csv("data/cleaned_payments.csv")

# Overall payment statistics
print("\nOVERALL PAYMENT STATISTICS")
print("--------------------------")
print(f"Total payment records: {len(payments):,}")
print(f"Total payment value: {payments['payment_value'].sum():,.2f}")
print(f"Average payment value: {payments['payment_value'].mean():,.2f}")
print(f"Median payment value: {payments['payment_value'].median():,.2f}")

# Payment method analysis
payment_method = (
    payments.groupby("payment_type")
    .agg(
        total_transactions=("payment_value", "count"),
        total_payment_value=("payment_value", "sum"),
        average_payment_value=("payment_value", "mean"),
        average_installments=("payment_installments", "mean")
    )
    .reset_index()
)

payment_method["transaction_share_percent"] = (
    payment_method["total_transactions"] /
    payment_method["total_transactions"].sum() * 100
)

payment_method["payment_value_share_percent"] = (
    payment_method["total_payment_value"] /
    payment_method["total_payment_value"].sum() * 100
)

payment_method = payment_method.sort_values(
    "total_payment_value",
    ascending=False
)

print("\nPAYMENT METHOD PERFORMANCE")
print("--------------------------")
print(payment_method.round(2).to_string(index=False))

payment_method.to_csv(
    "data/payment_method_analysis.csv",
    index=False
)

# Installment analysis
installment_analysis = (
    payments.groupby("payment_installments")
    .agg(
        transaction_count=("payment_value", "count"),
        total_payment_value=("payment_value", "sum"),
        average_payment_value=("payment_value", "mean")
    )
    .reset_index()
    .sort_values("payment_installments")
)

installment_analysis.to_csv(
    "data/payment_installment_analysis.csv",
    index=False
)

print("\nINSTALLMENT DISTRIBUTION")
print("------------------------")
print(installment_analysis.round(2).to_string(index=False))

# Chart 1: Payment method transaction count
plt.figure(figsize=(10, 6))

plt.bar(
    payment_method["payment_type"],
    payment_method["total_transactions"]
)

plt.title("Transactions by Payment Method")
plt.xlabel("Payment Method")
plt.ylabel("Number of Transactions")

plt.tight_layout()
plt.savefig("data/payment_method_transactions.png", dpi=300)
plt.show()

# Chart 2: Payment value by method
plt.figure(figsize=(10, 6))

plt.bar(
    payment_method["payment_type"],
    payment_method["total_payment_value"]
)

plt.title("Total Payment Value by Payment Method")
plt.xlabel("Payment Method")
plt.ylabel("Total Payment Value")

plt.tight_layout()
plt.savefig("data/payment_method_value.png", dpi=300)
plt.show()

# Chart 3: Installment distribution
plt.figure(figsize=(12, 6))

plt.bar(
    installment_analysis["payment_installments"],
    installment_analysis["transaction_count"]
)

plt.title("Transactions by Number of Installments")
plt.xlabel("Number of Installments")
plt.ylabel("Number of Transactions")

plt.tight_layout()
plt.savefig("data/payment_installment_distribution.png", dpi=300)
plt.show()

print("\nPayment behavior analysis completed!")
print("Three charts and two CSV reports saved in data/")