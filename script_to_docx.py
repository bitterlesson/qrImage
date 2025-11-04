#!/usr/bin/env python3
"""
Drama Script to DOCX Converter for English Learning
드라마 스크립트를 영어 공부용 Word 문서로 변환하는 도구
"""

import re
import argparse
from pathlib import Path
from typing import List, Tuple, Dict
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


class ScriptParser:
    """드라마 스크립트 파서 클래스"""

    def __init__(self):
        # 캐릭터 이름 패턴 (대문자로만 이루어진 줄)
        self.character_pattern = re.compile(r'^([A-Z][A-Z\s\-\'\.]+):\s*(.*)$')
        # 씬 헤더 패턴 (INT., EXT. 등)
        self.scene_pattern = re.compile(r'^(INT\.|EXT\.|INT/EXT\.)(.+)$', re.IGNORECASE)
        # 지문 패턴 (괄호 안의 텍스트)
        self.action_pattern = re.compile(r'\(([^)]+)\)')

    def parse_script(self, text: str) -> List[Dict]:
        """
        스크립트 텍스트를 파싱하여 구조화된 데이터로 변환

        Returns:
            List of dictionaries with 'type', 'content', 'character' keys
        """
        lines = text.split('\n')
        parsed_elements = []
        current_dialogue = None

        for line in lines:
            line = line.strip()

            # 빈 줄 스킵
            if not line:
                if current_dialogue:
                    current_dialogue = None
                continue

            # 씬 헤더 확인
            scene_match = self.scene_pattern.match(line)
            if scene_match:
                parsed_elements.append({
                    'type': 'scene',
                    'content': line
                })
                continue

            # 캐릭터 대사 확인
            char_match = self.character_pattern.match(line)
            if char_match:
                character = char_match.group(1).strip()
                dialogue = char_match.group(2).strip()
                current_dialogue = {
                    'type': 'dialogue',
                    'character': character,
                    'content': dialogue
                }
                parsed_elements.append(current_dialogue)
                continue

            # 대문자로만 이루어진 줄 (캐릭터 이름)
            if line.isupper() and len(line.split()) <= 4:
                current_dialogue = {
                    'type': 'dialogue',
                    'character': line,
                    'content': ''
                }
                parsed_elements.append(current_dialogue)
                continue

            # 현재 대사에 추가
            if current_dialogue and current_dialogue['type'] == 'dialogue':
                if current_dialogue['content']:
                    current_dialogue['content'] += ' ' + line
                else:
                    current_dialogue['content'] = line
            else:
                # 지문이나 설명
                parsed_elements.append({
                    'type': 'action',
                    'content': line
                })

        return parsed_elements


class DocxGenerator:
    """Word 문서 생성기 클래스"""

    def __init__(self, title: str = "Drama Script for English Learning"):
        self.doc = Document()
        self.title = title
        self._setup_styles()

    def _setup_styles(self):
        """문서 스타일 설정"""
        # 제목 추가
        title = self.doc.add_heading(self.title, 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # 설명 추가
        intro = self.doc.add_paragraph()
        intro.add_run("영어 학습용 드라마 스크립트").bold = True
        intro.alignment = WD_ALIGN_PARAGRAPH.CENTER

        self.doc.add_paragraph()  # 빈 줄

    def add_scene_header(self, content: str):
        """씬 헤더 추가"""
        heading = self.doc.add_heading(content, level=1)
        heading.runs[0].font.color.rgb = RGBColor(0, 51, 102)  # 다크 블루
        self.doc.add_paragraph()  # 빈 줄

    def add_dialogue(self, character: str, content: str):
        """대사 추가"""
        # 캐릭터 이름
        char_para = self.doc.add_paragraph()
        char_run = char_para.add_run(character)
        char_run.bold = True
        char_run.font.size = Pt(12)
        char_run.font.color.rgb = RGBColor(204, 0, 0)  # 빨간색

        # 대사 내용
        dialogue_para = self.doc.add_paragraph()
        dialogue_run = dialogue_para.add_run(content)
        dialogue_run.font.size = Pt(11)
        dialogue_para.paragraph_format.left_indent = Inches(0.5)
        dialogue_para.paragraph_format.space_after = Pt(10)

        # 단어/표현 노트 공간 (선택사항)
        note_para = self.doc.add_paragraph()
        note_run = note_para.add_run("📝 Notes: _" + "_" * 70)
        note_run.font.size = Pt(9)
        note_run.font.color.rgb = RGBColor(128, 128, 128)  # 회색
        note_para.paragraph_format.left_indent = Inches(0.5)
        note_para.paragraph_format.space_after = Pt(12)

        self.doc.add_paragraph()  # 빈 줄

    def add_action(self, content: str):
        """지문/액션 추가"""
        action_para = self.doc.add_paragraph()
        action_run = action_para.add_run(f"[{content}]")
        action_run.font.size = Pt(10)
        action_run.font.italic = True
        action_run.font.color.rgb = RGBColor(102, 102, 102)  # 회색
        action_para.paragraph_format.space_after = Pt(6)

    def add_vocabulary_section(self):
        """어휘 정리 섹션 추가"""
        self.doc.add_page_break()

        vocab_heading = self.doc.add_heading("Vocabulary & Expressions", level=1)
        vocab_heading.runs[0].font.color.rgb = RGBColor(0, 102, 51)  # 다크 그린

        table = self.doc.add_table(rows=1, cols=3)
        table.style = 'Light Grid Accent 1'

        # 헤더 설정
        header_cells = table.rows[0].cells
        header_cells[0].text = 'Word/Expression'
        header_cells[1].text = 'Meaning'
        header_cells[2].text = 'Example Sentence'

        # 헤더 스타일
        for cell in header_cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.bold = True

        # 빈 행 추가 (사용자가 직접 작성할 수 있도록)
        for _ in range(20):
            table.add_row()

    def save(self, output_path: str):
        """문서 저장"""
        self.doc.save(output_path)


def convert_script_to_docx(input_file: str, output_file: str, add_vocab_section: bool = True):
    """
    드라마 스크립트를 Word 문서로 변환

    Args:
        input_file: 입력 txt 파일 경로
        output_file: 출력 docx 파일 경로
        add_vocab_section: 어휘 정리 섹션 추가 여부
    """
    # 입력 파일 읽기
    input_path = Path(input_file)
    if not input_path.exists():
        raise FileNotFoundError(f"입력 파일을 찾을 수 없습니다: {input_file}")

    with open(input_file, 'r', encoding='utf-8') as f:
        script_text = f.read()

    # 스크립트 파싱
    parser = ScriptParser()
    parsed_elements = parser.parse_script(script_text)

    # 문서 생성
    title = input_path.stem.replace('_', ' ').title()
    generator = DocxGenerator(title=title)

    # 요소별로 문서에 추가
    for element in parsed_elements:
        if element['type'] == 'scene':
            generator.add_scene_header(element['content'])
        elif element['type'] == 'dialogue':
            generator.add_dialogue(element['character'], element['content'])
        elif element['type'] == 'action':
            generator.add_action(element['content'])

    # 어휘 정리 섹션 추가
    if add_vocab_section:
        generator.add_vocabulary_section()

    # 저장
    generator.save(output_file)
    print(f"✓ 변환 완료: {output_file}")


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(
        description="드라마 스크립트를 영어 공부용 Word 문서로 변환합니다."
    )
    parser.add_argument(
        'input',
        help='입력 스크립트 파일 (.txt)'
    )
    parser.add_argument(
        '-o', '--output',
        help='출력 파일 이름 (.docx)',
        default=None
    )
    parser.add_argument(
        '--no-vocab',
        action='store_true',
        help='어휘 정리 섹션을 추가하지 않음'
    )

    args = parser.parse_args()

    # 출력 파일명 설정
    if args.output is None:
        input_path = Path(args.input)
        output_file = input_path.with_suffix('.docx')
    else:
        output_file = args.output

    # 변환 실행
    try:
        convert_script_to_docx(
            args.input,
            str(output_file),
            add_vocab_section=not args.no_vocab
        )
    except Exception as e:
        print(f"✗ 오류 발생: {e}")
        return 1

    return 0


if __name__ == '__main__':
    exit(main())
