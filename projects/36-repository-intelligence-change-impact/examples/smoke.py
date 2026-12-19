from ai_native_portfolio.cli import demo

if __name__ == "__main__":
    result = demo()
    print(f"Impacted modules: {len(result['impacted_modules'])}")
    print(f"Affected tests: {len(result['affected_tests'])}")
