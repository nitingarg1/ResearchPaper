# IEEE Research Paper Writing Skill

A comprehensive OpenCode skill for writing publication-ready IEEE/ACM research papers with measured voice preservation, three execution workflows, bundled Python tooling, and real local verification (optional detection APIs).

## Scripts (verified)

```
python scripts/smoke_test.py        # sanity-check all scripts
python scripts/extract_corpus.py --mode parse --in <Sample/>   # measured style profile
python scripts/verify_paper.py paper.md --corpus corpus_stats.json  # real metrics
python scripts/to_ieee_docx.py paper.docx                      # IEEE two-column export
```
`verify_paper.py` is stdlib-only; `extract_corpus.py`/`to_ieee_docx.py` use python-docx/pdfplumber/Pillow when handling .docx/.pdf.

## Overview

This skill automates the entire research paper writing process while maintaining the user's authentic writing voice. It includes:

- **Phase 1: Topic Gathering** - Discuss and refine research topic
- **Phase 2: Approach Selection** - Choose between 3 execution workflows
- **Phase 3: Configuration** - Analyze style, select sources, set paper type
- **Phase 4: Planning** - Generate detailed outline and research plan with user approval
- **Phase 5: Execution** - Write paper using chosen approach (Guided/Batch/Modular)
- **Phase 6: Verification** - AI detection & fact-checking (mandatory hard gate)

## Key Features

### Authentic Voice Preservation
- Analyzes user's sample papers and writing style
- Extracts vocabulary patterns, sentence structure, argumentation style
- Applies style profile throughout generated paper
- Maintains unique writing characteristics to avoid AI detection

### Three Execution Workflows

1. **Guided Conversation** (3-4 hours)
   - Section-by-section writing
   - User provides feedback after each section
   - Iterative refinement
   - Best for: Detailed control and feedback

2. **Batch Processing** (1-2 hours)
   - Complete paper generated end-to-end
   - Minimal user interruption
   - Output ready for verification
   - Best for: Speed and convenience

3. **Modular Workflow** (2-3 hours)
   - User selects specific modules to execute
   - Modules: Research, Outline, Sections, Formatter
   - Build paper progressively
   - Best for: Flexibility and custom workflow

### Mandatory Verification (Hard Gate)

**Part 1: Local Metrics & Fact-Checking**
- Runs `scripts/verify_paper.py` for MEASURED Flesch, sentence variance, AI-tell + citation/abstract counts, style-match — no API needed
- Optional: 2 detection tools if keys configured (target < 15%, not the goal)
- Identifies all factual claims, verifies against sources, user approves corrections

**Part 2: Citation Audit & Report**
- Audits all citations for IEEE compliance
- Generates comprehensive verification report
- Issues compliance certificate
- Delivers publication-ready paper

## Installation

1. Clone or copy this skill to your OpenCode skills directory:
   ```
   ~/.config/opencode/skills/writing-ieee-research-papers/
   ```

2. (Optional) Add detection API keys in `config.json` — leave blank to skip; local verification needs none:
   ```json
   { "apiKeys": { "ORIGINALITY_API_KEY": "", "GPTZERO_API_KEY": "" } }
   ```

3. Update directory paths in `config.json` for your system:
   ```json
   {
     "directories": {
       "samplePapersPath": "/your/path/to/sample/papers/",
       "userWritingSamplesPath": "/your/path/to/writing/samples/",
       "outputPath": "./generated-papers/",
       "templatePath": "./skills/writing-ieee-research-papers/templates/",
       "workflowPath": "./skills/writing-ieee-research-papers/skill-workflows/"
     }
   }
   ```

4. Verify skill loads:
   ```bash
   opencode skill list | grep ieee-research
   ```

## Usage

### Quick Start

1. Invoke the skill:
   ```
   @ieee-research-paper write
   ```

2. Follow the workflow:
   - **Phase 1**: Discuss your research topic
   - **Phase 2**: Choose execution approach
   - **Phase 3**: Configure style, sources, paper type
   - **Phase 4**: Review and approve plan
   - **Phase 5**: Generate paper
   - **Phase 6**: Verify and receive final paper

3. Submit your publication-ready paper to IEEE journal/conference

### Detailed Workflow

Each phase has specific inputs and outputs:

#### Phase 1: Topic Gathering
- **Input**: User describes research interest
- **Output**: Refined research topic
- **Duration**: 10-15 minutes

#### Phase 2: Approach Selection
- **Input**: Choose Guided/Batch/Modular
- **Output**: Selected workflow
- **Duration**: 5 minutes

#### Phase 3: Configuration
- **Input**: Style samples, source preference, paper type
- **Output**: Configuration summary
- **Duration**: 10-15 minutes

#### Phase 4: Planning
- **Input**: Approve research question, outline, sources
- **Output**: Approved detailed plan
- **Duration**: 30-45 minutes

#### Phase 5: Execution
- **Input**: Execute paper generation
- **Output**: Complete paper (varies by workflow)
- **Duration**: 1-4 hours (depends on approach)

#### Phase 6: Verification
- **Input**: Approve AI detection and fact-checking results
- **Output**: Verified, publication-ready paper
- **Duration**: 45-60 minutes (Part 1) + 15-20 minutes (Part 2)

## Architecture

### Directory Structure

```
skills/writing-ieee-research-papers/
├── SKILL.md                              # Skill entry point
├── README.md                             # This file
├── config.json                           # Configuration
├── skill-workflows/
│   ├── phase1-topic-gathering.md
│   ├── phase2-approach-selection.md
│   ├── phase3-configuration.md
│   ├── phase4-planning.md
│   ├── phase5-execution.md
│   ├── phase6-verification-part1.md
│   └── phase6-verification-part2.md
└── templates/
    └── ieee-paper-template.md
```

### Workflow Phases

Each phase is implemented as a separate markdown file that:
1. Describes user interactions
2. Details skill processing
3. Specifies outputs and next steps
4. Includes hard gates where applicable

### Configuration

`config.json` contains:
- **AI Detection**: Tool APIs, thresholds (15%)
- **Sources**: Minimum (10), recommended (15), maximum (30)
- **IEEE Standards**: Conference/journal formats, formatting rules
- **Fact-Checking**: Verification sources and processes
- **Execution Approaches**: Guided/Batch/Modular settings
- **Directories**: Paths for samples, outputs, templates
- **API Keys**: Placeholders for detection tool credentials
- **Features**: Toggles for each capability

### Templates

`ieee-paper-template.md` provides:
- Complete section structure
- Writing guidelines for each section
- Formatting instructions
- Pre-submission checklist
- Examples and best practices

## Integration Points

### With OpenCode

This skill integrates with OpenCode's:
- **Task tool**: Used to spawn subagents for research, verification, and report generation
- **TodoWrite tool**: Tracks multi-phase workflow progress
- **Skill tool**: Loads workflow phases as needed
- **File operations**: Reads sample papers, generates outputs

### With External Services

The skill uses APIs from:
1. **Google Scholar** - Research source discovery
2. **IEEE Xplore** - IEEE publication search
3. **arXiv** - Preprint discovery
4. **Originality.ai** - AI detection
5. **Turnitin** - Plagiarism/AI detection
6. **GPTZero** - AI content detection
7. **Content at Scale** - AI detection

### Hard Gates

The skill enforces two hard gates:

1. **Phase 4 Approval Gate**: User must explicitly approve the plan before proceeding to execution
2. **Phase 6 Verification Gate**: Paper must pass AI detection (<15%) and fact-checking before marked publication-ready

Workflows cannot bypass these gates. If gates fail, users return to earlier phases for revision.

## Configuration

### API Keys

Register for and add API keys in `config.json`:

```json
{
  "apiKeys": {
    "ORIGINALITY_API_KEY": "your-key",
    "TURNITIN_API_KEY": "your-key",
    "GPTZERO_API_KEY": "your-key",
    "CONTENTSCALE_API_KEY": "your-key"
  }
}
```

To obtain keys:
- **Originality.ai**: Register at https://originality.ai
- **Turnitin**: Register at https://www.turnitin.com
- **GPTZero**: Register at https://www.gptzero.me
- **Content at Scale**: Register at https://www.contentatscale.ai

### Thresholds

Key configuration thresholds:

- **Local gates**: abstract 100-250 words, citations ≥10, style-match ≥70% (verify_paper.py)
- **AI Detection**: 15% (optional, only if API keys set)
- **Minimum Sources**: 10
- **Recommended Sources**: 15
- **Maximum Sources**: 30
- **Abstract Length**: 100-150 words
- **Conference Paper**: 8-12 pages
- **Journal Paper**: 15-20+ pages

Modify thresholds in `config.json` if needed for your use case.

## Extension Points

Developers can extend this skill by:

### Adding New AI Detection Tools

1. Add tool to `config.json` under `aiDetection.tools`
2. Implement API integration in Phase 6 Part 1
3. Update averaging logic to include new tool

### Adding New Execution Approaches

1. Create new approach file in `skill-workflows/`
2. Add approach to Phase 2 workflow
3. Implement execution logic matching other approaches

### Adding New Paper Formats

1. Extend `ieeeStandards` in `config.json`
2. Add new format to Phase 3: Configuration
3. Create format-specific templates

### Custom Verification Rules

1. Modify fact-checking sources in `config.json`
2. Add verification categories in Phase 6 Part 1
3. Update report templates in Phase 6 Part 2

## Troubleshooting

### API Connection Issues

- Verify API keys in `config.json`
- Check internet connectivity
- Ensure API services are not experiencing outages
- Check API rate limits and quota

### Style Profile Not Capturing Voice

- Ensure sample papers in `/Personal/ResearchPapers/Sample/` are representative
- Provide 2-3 samples for better pattern matching
- Use papers in target domain (AI, Cloud, etc.)
- Include papers written in your voice, not others' work

### Sources Not Discovered

- Verify search terms are specific enough
- Check date range filters in configuration
- Try alternative search terms
- Manually provide sources if auto-discovery fails

### Fact-Checking Failures

- Verify claims are supported by published research
- Cite authoritative sources for claims
- Clarify quantitative claims with proper context
- Use cited evidence, not unsupported assertions

### Verification Gate Not Passing

- AI Detection > 15%: Revise paper to be more authentic, apply style profile more consistently
- Fact-Checking Failures: Verify all claims and provide citations
- Citations Non-Compliant: Check IEEE citation format, ensure all references are in reference list

## Best Practices

### Before Starting

1. Prepare 2-3 sample papers that represent your writing style
2. Have research topic clearly defined
3. Gather or know where to find relevant sources
4. Review IEEE standards for your target venue

### During Execution

1. Provide detailed feedback in Guided mode for better results
2. Use Batch mode if you want to iterate quickly
3. Use Modular mode if you want fine-grained control
4. Review each section for tone and style

### Verification

1. Address all fact-checking flags
2. Don't bypass verification gates
3. Review AI detection results and revise if needed
4. Ensure all citations are proper IEEE format

### Post-Completion

1. Review verification report before submission
2. Check formatting matches target venue
3. Proofread final paper
4. Submit with verification report if venue allows

## Version History

### v1.0 (2025-06-09)
- Initial release
- Complete 6-phase workflow
- Three execution approaches
- Mandatory verification with hard gates
- Authentic voice preservation
- IEEE compliance checking

## Support

For issues or questions:
1. Check this README for troubleshooting
2. Review workflow files in `skill-workflows/`
3. Check `config.json` for configuration issues
4. Report bugs at: https://github.com/anomalyco/opencode/issues

## License

This skill is part of OpenCode and follows the same license terms.

## Contributing

To contribute improvements:
1. Extend configuration or templates
2. Add new verification sources
3. Implement additional AI detection tools
4. Create format-specific templates

Submit contributions following OpenCode contribution guidelines.
