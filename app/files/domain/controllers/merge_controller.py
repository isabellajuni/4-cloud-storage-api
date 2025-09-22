from PyPDF2 import PdfMerger
from app.files.domain.persistences.file_interface import FileInterface
from app.files.domain.bo.file_bo import FileBO
import io

class MergeController:
    def __init__(self, file_persistence: FileInterface):
        self.file_persistence = file_persistence

    async def __call__(self, file_id_1: int, file_id_2: int, owner_id: int, new_name: str) -> FileBO:
        file1 = await self.file_persistence.get_file(file_id_1)
        file2 = await self.file_persistence.get_file(file_id_2)
        if not file1 or not file2:
            raise ValueError("One of the files does not exist")

        merger = PdfMerger()
        merger.append(io.BytesIO(file1.content))
        merger.append(io.BytesIO(file2.content))
        output = io.BytesIO()
        merger.write(output)
        merger.close()

        new_file = FileBO(
            owner_id=owner_id,
            name=new_name,
            content=output.getvalue(),
            content_type="application/pdf",
        )
        return await self.file_persistence.create_file(new_file)
