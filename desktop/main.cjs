const { app, BrowserWindow, Menu } = require("electron");
const path = require("node:path");

function play() {
  const window = new BrowserWindow({
    width: 1200, height: 720, minWidth: 640, minHeight: 384,
    useContentSize: true, backgroundColor: "#100e23",
    icon: path.join(__dirname, "icon.png"),
    webPreferences: {
      sandbox: true, contextIsolation: true, nodeIntegration: false,
      autoplayPolicy: "no-user-gesture-required",
    },
  });
  window.webContents.setWindowOpenHandler(() => ({ action: "deny" }));
  window.webContents.on("will-navigate", event => event.preventDefault());
  window.loadFile(path.join(__dirname, "Party Street.html"));
}

if (!app.requestSingleInstanceLock()) app.quit();
else {
  app.on("second-instance", () => {
    const window = BrowserWindow.getAllWindows()[0];
    if (window?.isMinimized()) window.restore();
    window?.focus();
  });
  app.whenReady().then(() => {
    Menu.setApplicationMenu(process.platform === "darwin"
      ? Menu.buildFromTemplate([{ role: "appMenu" }, { role: "windowMenu" }])
      : null);
    play();
    app.on("activate", () => {
      if (!BrowserWindow.getAllWindows().length) play();
    });
  });
  app.on("window-all-closed", () => {
    if (process.platform !== "darwin") app.quit();
  });
}
