Local render gate for a page copy. See the [tools README](../README.md).

```
python3 site_render_gate.py --page fixtures/fixture_good_v1.html --out /tmp/gate_out   --requirements fixtures/requirements.txt --answers fixtures/answers.txt   --expected-text fixtures/expected_text.txt   --address "100 Example Street, Exampleton, ST 00000"   --wrong-address-regex "200 Example Street"
```

Needs Google Chrome and Python Playwright. The fixtures are synthetic test pages, not a real site.
