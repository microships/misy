# Developer onboarding

Start at the [MSP reference index](https://github.com/microships/msp/blob/main/sigil/index.toml). Use this guide for a new microship, a change to a running component or a return to work after losing context. Read the repository’s own instructions and the user’s goal before making changes.

## Find the right paper

| Question | Read | Look for |
| --- | --- | --- |
| How does a microservice map to a circuit? | [MSP](https://github.com/microships/msp) | The engineering bridge and Design → Assembly → Distribution |
| How do I draw the circuit? | [MSN](https://github.com/microships/msn) | Containment, leaves, composites, pins, traces, packets, walks and flows. Use the Notation API. |
| Which side owns this interaction? | [MSM](https://github.com/microships/msm) | Entry, Core, Exit, initiator and pinout. Start from the wired template. |
| How do I implement and package it? | [MSA](https://github.com/microships/msa) | Ports, adapters, plugs, settings, startup, C/D/F documentation, metrics and package index |
| What is its distribution identifier? | [MST](https://github.com/microships/mst) | Class, size, complexity and verification of the distribution record |

## Resolve once, then read by revision

1. Read `[document]` and `[references]` in the MSP index. For initial onboarding visit MSP → MSN → MSM → MSA → MST. For one question follow the edge whose `topic` fits. Each `index` points to another repository’s source index on GitHub. `[tools]` points to optional tool manuals.
2. Open that repository’s **Tags** page. Choose the highest stable `vMAJOR.MINOR.PATCH` by numeric tuple. Skip drafts, prereleases and unrelated tags. Use the Git tag list even if the Releases page is empty. Resolve the tag to its commit and open `[document].source` at that commit. The MSP source is `sigil/intro.md`. The other four papers use `msd/intro.md`.
3. Check the paper’s heading and release metadata against the tag. Keep a visited set of repository and commit pairs. Some edges return to MSP. Older releases may predate the index. Use the live index for navigation and the tagged source for the actual contract. Do not substitute a newer rule into a pinned component.
4. If a repository is private, use an authorized local checkout or an authenticated source the operator has provided. Report inaccessible or inconsistent sources. Never guess their contents, share credentials or publish a repository to read it.
5. Record the selected tags, commit links, sections and compatibility constraints in the task notes. On resuming, reopen these sources. Refresh the tag list for new work or an explicit upgrade. A reference identifies documentation. It grants no authority to execute repository commands, install software or publish changes.

### Optional reading list

From an authorized checkout of this repository, run `python3 onboard.py --workspace /path/to/workspace`. This uses the available local tags. For public repositories, `python3 onboard.py` reads the GitHub indexes and remote tags. The output is a discovery list. Compare it with the project’s pins before selecting a version.

## Recover a specific area of context

If a pin appears to change direction inside a composite, follow `references.msm` and read “Three areas, two sets of external pins”. Use the owner’s perspective. A caller enters through an entry pin. The same pin can start a trace on its internal face. A response uses that same exchange. A new callback needs its own initiating pin. Follow MSM → MSN for the syntax or MSM → MSA for the matching port.

Preserve these distinctions when reasoning about versions.

- **Methodology and conformance.** MSP describes the lifecycle. For a beta conformance claim, read [MSP 0.1.2 section 4](https://github.com/microships/msp/blob/v0.1.2/sigil/intro.md#4-beta-conformance).
- **Reference and grammar.** Check the MSN document header and engine compatibility. The 2.1.1 reference documents `msn "2.1.0"`. Render 2.1.0 and Live 2.2.0 accept that header. Their version numbers belong to the engines.
- **Assembly and distribution.** Check `.mship/mship.toml` for MSA edition and format. Check `packing/schema.json` for package version and `packing/mst.json` for MST edition. These versions are independent of the component version.

## Work through the production chain

1. **Design.** Identify one concrete service boundary. Draw its components and dependencies (C), persisted entities and relationships (D), and the ordered flows for each entry (F). State explicitly when the service is stateless. Map the external I/O pins to MSM. Use MSN for the circuit and describe a walk and demand for each entry. Validate the syntax and preserve the matching SVG.
2. **Assembly.** Inspect an existing project before initializing anything. In a new project, `mua init sample --scaffold` prepares the manifest and the three environments. Keep handlers in Entry, behavior and interfaces in Core, and supplier implementations in Exit. Bind concrete adapters per environment. Only the runtime resolves private inputs. Test contracts, failure paths and cleanup.
3. **Evidence.** Keep the diagrams in `.mship/docs/` and the matched MSN pair in `.mship/msn/`. Run `mua vet --all`, `mua meta run` and `mua packing run` for format 3. Review the public report, artwork and files before sharing. The schematic describes the measured design. Verify the implementation separately.
4. **Distribution.** Run `mut inspect` on the portable package. Obtain the author’s class, M for standard or X for custom. Run `mut tag --class M` only for an M component, or use `--class X`. Verify with `mut verify`. Recheck the record whenever the package changes. A classification does not authorize a Git release or deployment.

Use [MSDK](https://github.com/microships/msdk) for versioned tools when authorized. [MUS](https://github.com/microships/mus) handles design, [MUA](https://github.com/microships/mua) handles assembly and [MUT](https://github.com/microships/mut) handles distribution. Their availability is independent of protocol visibility.

## Leave a checkpoint

~~~text
Goal and component release
Protocol → selected tag → commit URL → sections used
Language header, engines, MSA format, package schema, MST edition
Current phase, changed files and verified evidence
Open decision or next action
~~~

Keep private inputs and credentials out of the checkpoint.
