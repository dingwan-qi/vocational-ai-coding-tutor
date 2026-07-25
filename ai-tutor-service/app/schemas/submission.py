from pydantic import BaseModel, ConfigDict, Field, model_validator


class SubmissionFile(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    file_name: str = Field(..., alias="fileName", min_length=1)
    content: str


class Submission(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    submission_id: str = Field(..., alias="submissionId")
    source_code: str | None = Field(default=None, alias="sourceCode")
    files: list[SubmissionFile] | None = None

    @model_validator(mode="after")
    def require_source_or_files(self) -> "Submission":
        has_source = bool(self.source_code and self.source_code.strip())
        has_files = bool(self.files)
        if not has_source and not has_files:
            raise ValueError("sourceCode 和 files 至少提供一个")
        return self
