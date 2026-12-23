# PixelShield
By DoomGuyyy

    pip install -r requirements.txt
    python app.py                    # web interface
    python shield.py my_photos/      # batch mode

An NVIDIA GPU is strongly recommended; CPU is very slow.

## Limits
Targets Stable Diffusion-style encoders. Other or newer AI editors may be unaffected,
and cropping, compression or purification tools can weaken the protection.

## Credit
Based on the encoder attack idea from PhotoGuard (Salman et al., 2023, MIT License):
https://github.com/MadryLab/photoguard

## How it works
![Conceptual illustration](how-it-works.png)

## Results
![Comparison](results.png)

Test on an AI-generated person with Stable Diffusion 1.5 img2img. The edit of the protected image was heavily degraded. Results vary between photos, and other editors have not been tested.

To build your own comparison:
```
python compare.py original.png edit.png protected_edit.png
```
