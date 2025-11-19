"""Prompt Function"""

def promptUser(message, options=None, boolean=False, deprecated_options=None):
    """Construct dynamic prompts for user input and return the user-entered value"""
    while True:
        if boolean:
            # Handle boolean (yes/no) prompt
            user_input = input(f"{message} (yes/no): ").strip().lower()
            if user_input in ('y', 'yes'):
                return True
            if user_input in ('n', 'no'):
                return False
            print("Please enter 'yes' or 'no'")
        elif options:
            # Handle options prompt
            options_str = "/".join(options)
            user_input = input(f"{message} ({options_str}): ").strip()
            if user_input in options:
                if deprecated_options and user_input in deprecated_options:
                    print(f"Warning: '{user_input}' is deprecated")
                return user_input
            print(f"Please enter one of: {options_str}")
        else:
            # Handle free-form input
            user_input = input(f"{message}: ").strip()
            if user_input:
                return user_input
            print("Please enter a value")
