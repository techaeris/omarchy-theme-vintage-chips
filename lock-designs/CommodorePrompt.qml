// Vintage Chips — CommodorePrompt Classic C64 Blue Card Lockscreen
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Classic Commodore 64 Blue (#2b5e8f) window card framed by Muted Commodore
// Sky (#c5d4e2) floating cleanly over the Vintage Cream desktop wallpaper,
// featuring crisp monospace time, date, BASIC V2 header, and passcode prompt.
// Edit here or with:
//   omarchy-shell lock editDesign my-commodoreprompt
import QtQuick
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 4
  loadBackground: true

  // Commodore 64 & Vintage Cream Palette
  readonly property color c64Blue: "#2b5e8f"
  readonly property color c64DeepBlue: "#204970"
  readonly property color c64Border: "#c5d4e2"
  readonly property color c64Text: "#f2ead8"
  readonly property color c64Muted: "#b4c9dc"
  readonly property color platinumBeige: "#e6dcc6"
  readonly property color crtAmber: "#fdb827"
  readonly property color appleRed: "#ff7a7a"

  readonly property color macGreen: "#61bb46"
  readonly property color macYellow: "#fdb827"
  readonly property color macOrange: "#f5821f"
  readonly property color macRed: "#e03a3e"
  readonly property color macPurple: "#963d97"
  readonly property color macBlue: "#009ddc"

  readonly property string monoFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["JetBrainsMono Nerd Font", "Adwaita Mono", "Liberation Mono", "DejaVu Sans Mono"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "monospace"
  }

  property bool useImperial: true

  function parseWeatherUnit(jsonText) {
    try {
      var cfg = JSON.parse(jsonText)
      if (cfg && Array.isArray(cfg.plugins)) {
        for (var i = 0; i < cfg.plugins.length; i++) {
          var p = cfg.plugins[i]
          if (p && p.id === "io.github.sirjul1337.lock-explorer" && typeof p.weatherUnit === "string") {
            var pu = p.weatherUnit.toLowerCase()
            if (pu === "metric" || pu === "c") return false
            if (pu === "imperial" || pu === "f") return true
          }
        }
      }
      var layout = cfg && cfg.bar && cfg.bar.layout
      if (layout && typeof layout === "object") {
        var zones = Object.keys(layout)
        for (var z = 0; z < zones.length; z++) {
          var list = layout[zones[z]]
          if (!Array.isArray(list)) continue
          for (var j = 0; j < list.length; j++) {
            var entry = list[j]
            if (entry && entry.id === "omarchy.weather" && typeof entry.unit === "string") {
              var u = entry.unit.toLowerCase()
              if (u === "metric") return false
              if (u === "imperial") return true
            }
          }
        }
      }
    } catch (e) {}
    return true
  }

  CappedFile {
    path: Quickshell.env("HOME") + "/.config/omarchy/shell.json"
    maxBytes: 65536
    onLoaded: lock.useImperial = lock.parseWeatherUnit(text())
  }

  LiveWeather {
    id: weather
    lock: lock
  }

  readonly property string weatherTemp: weather.current
    ? (lock.useImperial ? weather.current.temp_F + "°F" : weather.current.temp_C + "°C")
    : ""
  readonly property string weatherDisplay: weatherTemp.length > 0
    ? (weather.condition.length > 0 ? weatherTemp + "  •  " + weather.condition.toUpperCase() : weatherTemp)
    : ""

  readonly property bool activeInput: lock.authenticatingPassword || lock.passwordText.length > 0

  // 1. Subtle Vintage Cream Scrim over Active Vintage Chips Wallpaper
  Rectangle {
    anchors.fill: parent
    color: lock.platinumBeige
    opacity: 0.34
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Classic C64 Blue Window Card with Outer Light-Blue Border
  Rectangle {
    id: outerC64Border
    anchors.centerIn: parent
    width: Math.min(660, Math.round(lock.width * 0.48))
    height: c64Col.implicitHeight + 108
    radius: 6
    color: lock.c64Border
    border.width: 2
    border.color: "#23201b"

    // Inner Classic Commodore 64 Screen (#2b5e8f)
    Rectangle {
      anchors.fill: parent
      anchors.margins: 18
      radius: 2
      color: lock.c64Blue
      border.width: 1
      border.color: lock.c64DeepBlue

      Column {
        id: c64Col
        anchors.centerIn: parent
        width: parent.width - 52
        spacing: 14

        // Authentic Commodore 64 Boot Banner
        Text {
          anchors.horizontalCenter: parent.horizontalCenter
          text: "**** COMMODORE 64 BASIC V2 ****"
          textFormat: Text.PlainText
          color: lock.c64Border
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.88)
          font.weight: Font.Bold
          font.letterSpacing: 1.6
        }

        Text {
          anchors.horizontalCenter: parent.horizontalCenter
          text: "64K RAM SYSTEM  38911 BASIC BYTES FREE"
          textFormat: Text.PlainText
          color: lock.c64Muted
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.72)
          font.letterSpacing: 1.2
        }

        // Thin Classic Rainbow Divider
        Row {
          anchors.horizontalCenter: parent.horizontalCenter
          spacing: 3

          Rectangle { width: 32; height: 3; color: lock.macGreen }
          Rectangle { width: 32; height: 3; color: lock.macYellow }
          Rectangle { width: 32; height: 3; color: lock.macOrange }
          Rectangle { width: 32; height: 3; color: lock.macRed }
          Rectangle { width: 32; height: 3; color: lock.macPurple }
          Rectangle { width: 32; height: 3; color: lock.macBlue }
        }

        // Crisp Monospace Time Readout
        Text {
          visible: !lock.hideTime
          anchors.horizontalCenter: parent.horizontalCenter
          text: lock.clock("HH:mm")
          textFormat: Text.PlainText
          color: lock.c64Text
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 5.8)
          font.weight: Font.Bold
          font.letterSpacing: 6
        }

        // Monospace Date Readout
        Text {
          visible: !lock.hideTime
          anchors.horizontalCenter: parent.horizontalCenter
          text: (lock.date("dddd") + "  //  " + lock.date("yyyy-MM-dd")).toUpperCase()
          textFormat: Text.PlainText
          color: lock.c64Border
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.88)
          font.weight: Font.Medium
          font.letterSpacing: 2.2
        }

        Text {
          visible: lock.weatherDisplay.length > 0
          anchors.horizontalCenter: parent.horizontalCenter
          text: "WX: " + lock.weatherDisplay
          textFormat: Text.PlainText
          color: lock.crtAmber
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.78)
          font.letterSpacing: 1.8
        }

        // READY. Prompt
        Text {
          anchors.left: field.left
          text: "READY."
          textFormat: Text.PlainText
          color: lock.c64Border
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.82)
          font.weight: Font.Bold
          font.letterSpacing: 1.5
        }

        // Passcode Input
        PasswordField {
          id: field
          lock: lock
          anchors.horizontalCenter: parent.horizontalCenter
          width: Math.min(390, parent.width)
          height: 44
          radius: 2
          outlineThickness: 2
          showLockGlyph: false
          shakeOnFail: true
          textAlignment: TextInput.AlignLeft
          placeholder: lock.tr("LOAD \"SESSION\",8,1")
          color: lock.c64DeepBlue
          textColor: lock.c64Text
          mutedColor: lock.c64Muted
          accentColor: lock.crtAmber
          errorColor: lock.appleRed
          outlineColor: lock.activeInput ? lock.crtAmber : lock.c64Border
          outlineErrorColor: lock.appleRed
        }

        Binding {
          target: field.input
          property: "color"
          value: lock.c64Text
        }

        // Status Line
        Text {
          anchors.horizontalCenter: parent.horizontalCenter
          opacity: lock.snapshotMode ? 0 : 0.92
          text: lock.failedAttempts > 0
            ? ("?SYNTAX ERROR — " + lock.failedAttempts + " FAILED")
            : ("USER: " + lock.userName.toUpperCase() + "  •  VINTAGE CHIPS")
          textFormat: Text.PlainText
          color: lock.failedAttempts > 0 ? lock.appleRed : lock.c64Muted
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.76)
          font.letterSpacing: 1.8
        }
      }
    }
  }
}
