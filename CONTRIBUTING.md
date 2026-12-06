# Contributing / Katkıda Bulunma

Thank you for your interest! / İlginiz için teşekkürler!

## Reporting bugs / Hata bildirme

1. Search existing issues first. / Önce mevcut Issue'lara bakın.
2. Open a **Bug report** issue and include: Windows version, `python --version`, steps to reproduce, and an exported debug log (see [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md#collecting-information-for-an-issue--issue-için-bilgi-toplama)).
3. **Never** attach `aygaz_config.json`, your price history or anything personal. / Kişisel dosya **eklemeyin**.

If prices stopped being read, the website layout has most likely changed; please mention the date it last worked.
Fiyatlar okunmuyorsa site yapısı büyük ihtimalle değişmiştir; en son ne zaman çalıştığını yazın.

## Suggesting features / Özellik önerme

Open a **Feature request** issue. Check [ROADMAP.md](ROADMAP.md) first.

## Code changes / Kod değişiklikleri

1. Fork / branch: `feature/<short-name>` or `fix/<short-name>`.
2. Set up: `setup.bat` (or see [docs/INSTALLATION_EN.md](docs/INSTALLATION_EN.md)).
3. Keep changes small and focused; follow the existing style (Turkish UI texts and comments, English identifiers).
4. Test manually: setup dialog, one full check, the pop-up, settings, tray menu. If you change the UI, regenerate screenshots with `python tools/make_screenshots.py`.
5. Add a line under `[Unreleased]` in [CHANGELOG.md](CHANGELOG.md).
6. Open a pull request describing what you tested.

Rules / Kurallar:
- No secrets, no personal data, no real price-history files in commits.
- Do not add new dependencies without discussing them in an issue first.
- Do not add tracking, analytics or telemetry.
- Do not use Aygaz logos or brand images in the app or the docs.

## License of contributions / Katkıların lisansı

The project is licensed under **GPL-3.0** ([LICENSE](LICENSE)). By submitting a contribution you agree that it is released under the same license. For larger pull requests, please open an issue first.
Proje **GPL-3.0** ile lisanslanmıştır. Gönderdiğiniz katkılar da aynı lisansla yayınlanır. Büyük PR'lardan önce lütfen Issue açın.

## AI coding agents / Yapay zekâ kodlama ajanları

Read [AGENTS.md](AGENTS.md) before making changes.
