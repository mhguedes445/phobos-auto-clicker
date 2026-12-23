from core.clicker_engine import ClickerEngine
from core.controller import ClickerController
from visual.interface import ClickerInterface


if __name__ == "__main__":
    app = ClickerInterface()
    controller = ClickerController(app)
    app.protocol("WM_DELETE_WINDOW", controller.close)
    app.mainloop()