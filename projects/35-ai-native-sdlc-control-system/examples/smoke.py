from ai_native_portfolio.cli import demo

if __name__ == "__main__":
    result = demo()
    print(f"SDLC demo status: {result['status']}")
    print(f"Stages recorded: {len(result['trace'])}")
