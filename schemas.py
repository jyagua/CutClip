from pydantic import BaseModel
from typing import Optional


class VideoDTO(BaseModel):
    videoId: str
    title: str
    channelTitle: str
    viewCount: int
    likeCount: Optional[int] = None
    publishedAt: str
    thumbnailUrl: str
    videoUrl: str
    categoryId: Optional[str] = None


class ViralCut(BaseModel):
    titulo_sugerido: str
    start: str
    end: str
    duracao: int
    por_que_e_viral: str
    legenda: str
    plataforma_ideal: str


class CutSuggestRequest(BaseModel):
    videoUrls: list[str]
    numCuts: int = 5


class CutSuggestResponse(BaseModel):
    videoUrls: list[str]
    videoIds: list[str]
    cuts: list[ViralCut]


class CutRequest(BaseModel):
    videoId: str
    cuts: list[ViralCut]


class CutResult(BaseModel):
    videoId: str
    clipPath: str
    start: str
    end: str
    duracao: int
    titulo_sugerido: str
    plataforma_ideal: str
    legenda: str


class DownloadRequest(BaseModel):
    videoId: str


class DownloadResult(BaseModel):
    videoId: str
    title: str
    filePath: str


class PipelineResult(BaseModel):
    videoId: str
    title: str
    channelTitle: str
    cuts: list[CutResult]
