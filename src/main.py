import sys
import os

# Add the project root directory to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ui.app_ui import CoffeeRecommenderApp

def main():
    """
    Main entry point for Coffee Recommender App.
    """
    print("Starting Coffee Recommender...")
    app = CoffeeRecommenderApp()
    app.mainloop()

if __name__ == "__main__":
    main()
