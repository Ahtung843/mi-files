import pyautogui
import time
import threading
import keyboard  # Import the keyboard library

# Global variables
running = False  # Script initially inactive
holding = False   # Indicates if the script should be holding the mouse
mouse_held = False # Indicates if the mouse button is currently held down
smoothing = 0.1 # Smoothing factor (adjust for desired smoothness)

def hold_right_mouse():
    """
    Holds down the right mouse button when the cursor moves, and releases it when stopped,
    with smoothing for the mouse movements.
    """
    global holding, mouse_held, smoothing
    last_x, last_y = pyautogui.position()
    target_x, target_y = last_x, last_y  # Initialize target position

    while holding:
        current_x, current_y = pyautogui.position()

        # Update target position if the current position has changed
        if (current_x, current_y) != (last_x, last_y):
            target_x, target_y = current_x, current_y

        # Move towards the target position with smoothing
        distance = ((target_x - last_x)**2 + (target_y - last_y)**2)**0.5  # Calculate distance
        if distance > 1:  # Only move if the distance is significant (prevent tiny movements)
            last_x += (target_x - last_x) * smoothing
            last_y += (target_y - last_y) * smoothing
            pyautogui.moveTo(int(last_x), int(last_y), duration=0) # Move instantly

            if not mouse_held:
                pyautogui.mouseDown(button='right')
                mouse_held = True

        elif mouse_held:
            # Stop holding the button if the mouse has stopped moving and the button is held
            pyautogui.mouseUp(button='right')
            mouse_held = False
        time.sleep(0.01)  # Reduce sleep time for smoother movement


    # Ensure the button is released when the thread exits.
    if mouse_held:
        pyautogui.mouseUp(button='right')
        mouse_held = False


def toggle_script():
    """
    Toggles the script on or off.
    """
    global running, holding, hold_thread

    running = not running  # Toggle the running state

    if running and not holding:
        # Start the thread only if it's not already running
        holding = True
        print("Скрипт активирован. Движение мыши будет зажимать правую кнопку (сглажено).")
        hold_thread = threading.Thread(target=hold_right_mouse)
        hold_thread.daemon = True
        hold_thread.start()
    elif not running and holding:
        # Stop the thread
        holding = False
        print("Скрипт остановлен.")
        hold_thread.join()  # Wait for the thread to finish


def main():
    """
    Main function to set up the hotkey and keep the program running.
    """
    global hold_thread

    print("Программа запущена.  Нажмите 'F' для активации/деактивации.\n")

    keyboard.add_hotkey('F', toggle_script)  # Register the hotkey

    try:
        keyboard.wait()  # Keep the program running until any key is pressed (not just F)
    except KeyboardInterrupt:
        print("\nПрограмма завершена.")
        if running:
           toggle_script() # stop script first


if __name__ == "__main__":
    hold_thread = None  # Initialize hold_thread
    main()
