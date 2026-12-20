from fastapi import FastAPI


def create_App() -> FastAPI:
    app = FastAPI(
        title = 'RAG Pipeline',
        description = 'A Retrieval-Augmented Generation (RAG) pipeline for question answering and information retrieval.',  
        version = '1.0.0',

    )


    @app.get("/health_check")
    async def health_check():
        return {"status": "healthy"}

    return app

app = create_App()