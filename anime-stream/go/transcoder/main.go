// Command transcoder prepares FFmpeg transcoding jobs for the anime
// streaming platform's media pipeline. It builds the command line that
// an external FFmpeg binary would execute and validates the requested
// output renditions. The binary itself is invoked out of process via
// os/exec; this program does not embed or run FFmpeg directly.
package main

import (
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
)

// Rendition describes a single output profile.
type Rendition struct {
	Name       string
	Resolution string
	VideoBitrate string
	AudioBitrate string
}

// renditions is the set of profiles produced for adaptive streaming.
var renditions = []Rendition{
	{"360p", "640x360", "800k", "96k"},
	{"480p", "854x480", "1200k", "128k"},
	{"720p", "1280x720", "2500k", "192k"},
	{"1080p", "1920x1080", "5000k", "256k"},
}

// buildArgs constructs the FFmpeg argument slice for one rendition.
func buildArgs(input, outputDir, baseName string, r Rendition) []string {
	out := filepath.Join(outputDir, fmt.Sprintf("%s_%s.mp4", baseName, r.Name))
	args := []string{
		"-y",
		"-i", input,
		"-vf", fmt.Sprintf("scale=%s", r.Resolution),
		"-c:v", "libx264",
		"-b:v", r.VideoBitrate,
		"-c:a", "aac",
		"-b:a", r.AudioBitrate,
		"-preset", "fast",
		"-movflags", "+faststart",
		out,
	}
	return args
}

// runJob dispatches one FFmpeg invocation. The actual exec is guarded so
// that missing FFmpeg does not crash the planner; callers may toggle
// dryRun to only print the intended command.
func runJob(input, outputDir, baseName string, r Rendition, dryRun bool) error {
	if err := os.MkdirAll(outputDir, 0o755); err != nil {
		return fmt.Errorf("create output dir: %w", err)
	}
	args := buildArgs(input, outputDir, baseName, r)
	if dryRun {
		fmt.Printf("[dry-run] ffmpeg %s\n", strings.Join(args, " "))
		return nil
	}
	cmd := exec.Command("ffmpeg", args...)
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	return cmd.Run()
}

func main() {
	if len(os.Args) < 3 {
		fmt.Fprintln(os.Stderr, "usage: transcoder <input> <output_dir> [--run]")
		os.Exit(2)
	}
	input := os.Args[1]
	outputDir := os.Args[2]
	dryRun := true
	for _, a := range os.Args[3:] {
		if a == "--run" {
			dryRun = false
		}
	}

	info, err := os.Stat(input)
	if err != nil || info.IsDir() {
		fmt.Fprintf(os.Stderr, "invalid input file: %s\n", input)
		os.Exit(1)
	}

	baseName := strings.TrimSuffix(filepath.Base(input), filepath.Ext(input))
	fmt.Printf("Planning transcoding for %s into %d renditions\n", input, len(renditions))
	for _, r := range renditions {
		if err := runJob(input, outputDir, baseName, r, dryRun); err != nil {
			fmt.Fprintf(os.Stderr, "rendition %s failed: %v\n", r.Name, err)
			os.Exit(1)
		}
	}
	fmt.Println("Transcoding plan complete.")
}
