import sys
from model.train import train_model
from model.evaluate import evaluate_model
from model.predict import predict_text

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py [train|evaluate|predict] [optional: text]")
        return
    cmd = sys.argv[1].lower()
    if cmd == "train":
        train_model()
    elif cmd == "evaluate":
        evaluate_model()
    elif cmd == "predict":
        if len(sys.argv) < 3:
            print("Usage: python main.py predict \"your text here\"")
            return
        text = " ".join(sys.argv[2:])
        print(predict_text(text))
    else:
        print(f"Unknown command: {cmd}")

if __name__ == "__main__":
    main()
