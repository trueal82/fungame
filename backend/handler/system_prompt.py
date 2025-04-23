from fastapi import Request, HTTPException


import adapter.system_prompt.system_prompt_fs as system_prompt

def system_prompt_get():
    try:
        return system_prompt.get_system_prompts()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

def system_prompt_post(request: Request):
    try:
        return system_prompt.post_system_prompts(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e