# Footage for the samples

The stock-footage clips are not stored in this repository. They come from two free clips on Pexels, used under the [Pexels licence](https://www.pexels.com/license/).

| Clip | Source page | Creator | Original | Used |
|---|---|---|---|---|
| A2 | https://www.pexels.com/video/aerial-overview-of-industrial-facility-in-navi-mumbai-30666509/ | Bhavesh Mariyappa | 2560x1440, 59.94 fps, 57.1 s, SHA-256 510CA6220379CD80B2A5B48BEDD70D44222206FFBF066C00C61FB578E75E3534 | 32.000 to 36.800 s, as clip-a-a2.mp4 |
| A1 | https://www.pexels.com/video/aerial-view-of-industrial-facility-in-mumbai-30666505/ | Bhavesh Mariyappa | 2560x1440, 59.94 fps, 25.6 s, SHA-256 591001E22C17098668D47B339FC716C43D3D0A9C6B2A4E26DB1B38A1AA6CBB5D | 0.000 to 11.200 s, as clip-b-a1.mp4 |

The creator's own descriptions call these Navi Mumbai and Mumbai. That was not independently verified, so the samples make no claim about where the footage was filmed.

To rebuild the sample: download the two originals (the 2560x1440 size) from those pages, then run prepare-footage.ps1 -A1 <file> -A2 <file>. The script downloads nothing and checks the hashes above.

Prepared clips (for reference): clip-a-a2.mp4 144 frames, SHA-256 A68F76A3141AFBACA43E2BD4090E17997C16549F4C1FE73893AA31459C5AA27C; clip-b-a1.mp4 336 frames, SHA-256 23783BB6C225D12C6A0894BF1AA0CB97794F19ACD29C5A65D24D6B8C51B795F5.
