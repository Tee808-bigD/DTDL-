# DTDL Customer Intelligence Platform

## Streamlit Cloud Deployment

1. Connect this repo to Streamlit Cloud
2. Set main file to: `streamlit_app.py`
3. Add secrets in Streamlit Cloud:
   - Go to App Settings → Secrets
   - Add: `NVIDIA_API_KEY = "your-key-here"`
4. Deploy!

## Local Development

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```
