package main

import (
	"bytes"
	"io"
	"math"
	"strings"

	"github.com/hajimehoshi/ebiten/v2/audio"
	"github.com/hajimehoshi/ebiten/v2/audio/vorbis"
)

const rate = 44100

var (
	actx    *audio.Context
	sounds  = map[string][]byte{}
	wanted  string // song asked for
	playing string
	player  *audio.Player
	vol     float64
	lastSfx = map[string]int64{}
)

func initAudio() {
	actx = audio.NewContext(rate)
	l, _ := files.ReadDir("assets/sfx")
	for _, e := range l {
		b, _ := files.ReadFile("assets/sfx/" + e.Name())
		s, err := vorbis.DecodeWithSampleRate(rate, bytes.NewReader(b))
		if err != nil {
			continue
		}
		if pcm, err := io.ReadAll(s); err == nil {
			sounds[strings.TrimSuffix(e.Name(), ".ogg")] = pcm
		}
	}
}

func sfx(name string) {
	if actx == nil || save.Sfx <= 0 || tick-lastSfx[name] < 3 {
		return
	}
	lastSfx[name] = tick
	if b := sounds[name]; b != nil {
		p := actx.NewPlayerFromBytes(b)
		p.SetVolume(save.Sfx * save.Sfx)
		p.Play()
	}
}

func song(name string) { wanted = name }

// updateMusic fades from one song to the next and keeps the volume right.
func updateMusic() {
	if actx == nil {
		return
	}
	if playing != wanted {
		vol = math.Max(0, vol-.02)
		if vol > 0 && player != nil {
			player.SetVolume(vol * save.Music * save.Music)
			return
		}
		if player != nil {
			player.Close()
			player = nil
		}
		playing = wanted
		b, err := files.ReadFile("assets/music/" + playing + ".ogg")
		if err != nil {
			return
		}
		s, err := vorbis.DecodeWithSampleRate(rate, bytes.NewReader(b))
		if err != nil {
			return
		}
		player, err = actx.NewPlayer(audio.NewInfiniteLoop(s, s.Length()))
		if err != nil {
			player = nil
			return
		}
		player.SetVolume(0)
		player.Play()
	}
	if player != nil {
		vol = math.Min(1, vol+.012)
		player.SetVolume(vol * save.Music * save.Music)
	}
}
