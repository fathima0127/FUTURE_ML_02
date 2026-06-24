import pandas as pd
from classifier import TicketClassifier

def main():
    df = pd.read_csv('../dataset/support_tickets.csv')

    classifier = TicketClassifier()
    metrics = classifier.train(df)

    classifier.save()

    print("\n" + "=" * 50)
    print("TRAINING COMPLETE")
    print("=" * 50)
    print(f"Category Accuracy: {metrics['category_accuracy']:.2%}")
    print(f"Priority Accuracy: {metrics['priority_accuracy']:.2%}")

if __name__ == "__main__":
    main()
