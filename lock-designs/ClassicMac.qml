// Vintage Chips — ClassicMac Minimalist Vintage Beige Frame Lockscreen
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Aged Platinum Beige (#e6dcc6) & Warm Putty Plastic (#d8ccb2) screen frame
// with crisp Deep Espresso Charcoal (#23201b / #12100d) typography, beveled
// CRT hairline border, tiny 6-color Macintosh rainbow stripe accent, live
// weather readout, and centered passcode input.
// Edit here or with:
//   omarchy-shell lock editDesign my-classicmac
import QtQuick
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 6
  loadBackground: false

  // Vintage Chips Light Palette
  readonly property color platinumBeige: "#e6dcc6"
  readonly property color puttyPlastic: "#d8ccb2"
  readonly property color bezelGray: "#cbc0a6"
  readonly property color ivoryKeycap: "#efe7d5"
  readonly property color bezelLine: "#a3967e"
  readonly property color bezelDark: "#6f6554"
  readonly property color espressoInk: "#23201b"
  readonly property color crtBlack: "#12100d"
  readonly property color taupeMuted: "#6a6255"
  readonly property color c64Blue: "#2b5e8f"
  readonly property color skySelect: "#c5d4e2"
  readonly property color appleRed: "#b83232"

  // Classic 6-Color Macintosh Rainbow Accents
  readonly property color macGreen: "#61bb46"
  readonly property color macYellow: "#fdb827"
  readonly property color macOrange: "#f5821f"
  readonly property color macRed: "#e03a3e"
  readonly property color macPurple: "#963d97"
  readonly property color macBlue: "#009ddc"

  readonly property string displayFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["Commissioner", "Adwaita Sans", "Noto Sans", "Liberation Sans"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "sans-serif"
  }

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

  // 1. Aged Platinum Beige Canvas with Subtle Warm Putty Vignette
  Rectangle {
    anchors.fill: parent
    gradient: Gradient {
      GradientStop { position: 0.0; color: "#ece3d0" }
      GradientStop { position: 0.55; color: lock.platinumBeige }
      GradientStop { position: 1.0; color: lock.puttyPlastic }
    }
  }

  // 2. Minimalist Outer Chassis Hairline Frame & Corner Vents
  Canvas {
    anchors.fill: parent
    onPaint: {
      var ctx = getContext("2d")
      ctx.clearRect(0, 0, width, height)
      var m = 28

      // Outer drafting hairline border
      ctx.strokeStyle = "rgba(111, 101, 84, 0.36)"
      ctx.lineWidth = 1.5
      ctx.strokeRect(m, m, width - 2 * m, height - 2 * m)

      // Inner subtle highlight bevel
      ctx.strokeStyle = "rgba(242, 234, 216, 0.72)"
      ctx.lineWidth = 1.0
      ctx.strokeRect(m + 4, m + 4, width - 2 * (m + 4), height - 2 * (m + 4))

      // Subtle cooling vent slots (top-left & top-right)
      ctx.fillStyle = "rgba(111, 101, 84, 0.28)"
      for (var i = 0; i < 6; i++) {
        ctx.fillRect(m + 24 + i * 9, m + 16, 4, 14)
        ctx.fillRect(width - m - 28 - i * 9, m + 16, 4, 14)
      }
    }
    onWidthChanged: requestPaint()
    onHeightChanged: requestPaint()
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 3. Minimalist Vintage Macintosh Screen Frame Card
  Rectangle {
    id: macFrame
    anchors.centerIn: parent
    width: Math.min(640, Math.round(lock.width * 0.46))
    height: contentCol.implicitHeight + 92
    radius: 10
    color: lock.puttyPlastic
    border.width: 2
    border.color: lock.bezelDark

    // Inner recessed CRT bezel panel
    Rectangle {
      anchors.fill: parent
      anchors.margins: 14
      radius: 6
      color: lock.ivoryKeycap
      border.width: 1
      border.color: lock.bezelLine

      // Classic Macintosh Top Titlebar Stripe
      Rectangle {
        id: titleBar
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        height: 28
        radius: 5
        color: lock.platinumBeige
        border.width: 1
        border.color: lock.bezelLine

        Row {
          anchors.left: parent.left
          anchors.leftMargin: 12
          anchors.verticalCenter: parent.verticalCenter
          spacing: 3

          Rectangle { width: 10; height: 6; color: lock.macGreen }
          Rectangle { width: 10; height: 6; color: lock.macYellow }
          Rectangle { width: 10; height: 6; color: lock.macOrange }
          Rectangle { width: 10; height: 6; color: lock.macRed }
          Rectangle { width: 10; height: 6; color: lock.macPurple }
          Rectangle { width: 10; height: 6; color: lock.macBlue }
        }

        Text {
          anchors.centerIn: parent
          text: "VINTAGE CHIPS  //  SYSTEM 6.0.8"
          textFormat: Text.PlainText
          color: lock.espressoInk
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.72)
          font.weight: Font.Bold
          font.letterSpacing: 2.2
        }
      }

      Column {
        id: contentCol
        anchors.top: titleBar.bottom
        anchors.topMargin: 28
        anchors.horizontalCenter: parent.horizontalCenter
        width: parent.width - 56
        spacing: 16

        // Crisp Dark Charcoal Clock
        Row {
          visible: !lock.hideTime
          anchors.horizontalCenter: parent.horizontalCenter
          spacing: 4

          Text {
            text: lock.clock("HH")
            textFormat: Text.PlainText
            color: lock.crtBlack
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 6.8)
            font.weight: Font.Bold
            font.letterSpacing: 3
          }

          Text {
            text: ":"
            textFormat: Text.PlainText
            color: lock.c64Blue
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 5.8)
            font.weight: Font.Medium
            anchors.verticalCenter: parent.verticalCenter
            anchors.verticalCenterOffset: -4
          }

          Text {
            text: lock.clock("mm")
            textFormat: Text.PlainText
            color: lock.espressoInk
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 6.8)
            font.weight: Font.Bold
            font.letterSpacing: 3
          }
        }

        // Tiny 6-Color Macintosh Rainbow Accent Stripe
        Row {
          anchors.horizontalCenter: parent.horizontalCenter
          spacing: 4

          Rectangle { width: 26; height: 3; radius: 1; color: lock.macGreen }
          Rectangle { width: 26; height: 3; radius: 1; color: lock.macYellow }
          Rectangle { width: 26; height: 3; radius: 1; color: lock.macOrange }
          Rectangle { width: 26; height: 3; radius: 1; color: lock.macRed }
          Rectangle { width: 26; height: 3; radius: 1; color: lock.macPurple }
          Rectangle { width: 26; height: 3; radius: 1; color: lock.macBlue }
        }

        // Date & Weather
        Text {
          visible: !lock.hideTime
          anchors.horizontalCenter: parent.horizontalCenter
          text: (lock.date("dddd") + "  •  " + lock.date("MMM d, yyyy")).toUpperCase()
          textFormat: Text.PlainText
          color: lock.espressoInk
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.86)
          font.weight: Font.Medium
          font.letterSpacing: 2.2
        }

        Text {
          visible: lock.weatherDisplay.length > 0
          anchors.horizontalCenter: parent.horizontalCenter
          text: lock.weatherDisplay
          textFormat: Text.PlainText
          color: lock.c64Blue
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.80)
          font.weight: Font.Medium
          font.letterSpacing: 1.8
        }

        // Passcode Field
        PasswordField {
          id: field
          lock: lock
          anchors.horizontalCenter: parent.horizontalCenter
          width: Math.min(360, parent.width)
          height: 44
          radius: 4
          outlineThickness: 1
          showLockGlyph: false
          shakeOnFail: true
          textAlignment: TextInput.AlignHCenter
          placeholder: lock.tr("ENTER PASSCODE")
          color: lock.platinumBeige
          textColor: lock.crtBlack
          mutedColor: lock.taupeMuted
          accentColor: lock.c64Blue
          errorColor: lock.appleRed
          outlineColor: lock.activeInput ? lock.c64Blue : lock.bezelLine
          outlineErrorColor: lock.appleRed
        }

        Binding {
          target: field.input
          property: "color"
          value: lock.crtBlack
        }

        // Footer Status
        Text {
          anchors.horizontalCenter: parent.horizontalCenter
          opacity: lock.snapshotMode ? 0 : 0.90
          text: lock.failedAttempts > 0
            ? lock.tr(lock.failedAttempts === 1 ? "1 FAILED ATTEMPT" : "%1 FAILED ATTEMPTS").arg(lock.failedAttempts)
            : (lock.userName.toUpperCase() + "  //  WORKSTATION LOCKED")
          textFormat: Text.PlainText
          color: lock.failedAttempts > 0 ? lock.appleRed : lock.taupeMuted
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.74)
          font.letterSpacing: 2.0
        }
      }
    }
  }
}
