import json, subprocess
body = {'prompt': 'Calm, curious instrumental library music for a short science documentary about the human skin and the body healing itself. 105 BPM, soft marimba and pizzicato strings, light warm pads, gentle steady pulse, no drum hits, no vocals, unobtrusive background under narration, consistent from start to end.',
        'music_length_ms': 48000, 'force_instrumental': True}
json.dump(body, open('m.json', 'w'))
r = subprocess.run(['curl', '-s', '-w', '%{http_code}', '-o', 'musica.mp3', '-X', 'POST', 'https://api.elevenlabs.io/v1/music',
                    '-H', 'xi-api-key: dummy', '-H', 'Content-Type: application/json', '--data-binary', '@m.json'], capture_output=True, text=True)
print(r.stdout)
