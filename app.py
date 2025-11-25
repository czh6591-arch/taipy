from taipy.gui import Gui

# 创建一个简单的Taipy应用程序
gui = Gui(page="<|Hello Taipy|>")

# 运行应用程序
gui.run(debug=True, port=8000)