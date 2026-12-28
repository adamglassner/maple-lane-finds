package main

import (
	"os"
	"os/exec"
	"path/filepath"
	"sync/atomic"
)

// The original Maple Lane Finds (1.0) ships next to the game as Classic\MapleLaneFindsClassic.exe.
// It keeps its own saves (%APPDATA%\MapleLaneFinds), so 1.0 players keep their progress there.

var classicRunning atomic.Bool

func classicPath() string {
	exe, err := os.Executable()
	if err != nil {
		return ""
	}
	p := filepath.Join(filepath.Dir(exe), "Classic", "MapleLaneFindsClassic.exe")
	if _, err := os.Stat(p); err != nil {
		return ""
	}
	return p
}

// playClassic starts the 1.0 game. This game goes quiet until it closes again.
func playClassic() {
	p := classicPath()
	if p == "" || classicRunning.Load() {
		return
	}
	cmd := exec.Command(p)
	cmd.Dir = filepath.Dir(p)
	if err := cmd.Start(); err != nil {
		openCard("Couldn't Start Classic", "Maple Lane Finds Classic didn't start: "+err.Error(), &Button{Label: "OK", Do: closeCard})
		return
	}
	classicRunning.Store(true)
	stopMusic()
	go func() {
		_ = cmd.Wait()
		classicRunning.Store(false)
	}()
}

func stopMusic() {
	if player != nil {
		player.Close()
		player = nil
	}
	vol, playing, wanted = 0, "", ""
}
