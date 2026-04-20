import { PageContainer } from '../components/layout/PageContainer';
import { PageHeader } from '../components/layout/PageHeader';
import { Section } from '../components/layout/Section';
import { StatTile } from '../components/data/StatTile';
import { Pill } from '../components/data/Pill';
import { TitleBlock } from '../components/sermon/TitleBlock';
import { Card } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { FileText, FileAudio, Database as DatabaseIcon, Folder, ChevronDown, ChevronUp } from 'lucide-react';
import { useState } from 'react';

interface LibraryRow {
  id: string;
  title: string;
  date: string;
  speaker: string;
  hasTranscript: boolean;
  hasAudio: boolean;
  hasEmbeddings: boolean | 'generating';
  takeawayCount: number;
  quoteCount: number;
}

const mockData: LibraryRow[] = [
  { id: 'SRM001', title: 'The Power of Faith in Difficult Times', date: '2026-04-13', speaker: 'Pastor John Smith', hasTranscript: true, hasAudio: true, hasEmbeddings: true, takeawayCount: 4, quoteCount: 3 },
  { id: 'SRM002', title: 'Walking in Grace and Truth', date: '2026-04-06', speaker: 'Pastor Sarah Johnson', hasTranscript: true, hasAudio: true, hasEmbeddings: true, takeawayCount: 5, quoteCount: 2 },
  { id: 'SRM003', title: 'Understanding Biblical Wisdom', date: '2026-03-30', speaker: 'Pastor John Smith', hasTranscript: true, hasAudio: true, hasEmbeddings: 'generating', takeawayCount: 3, quoteCount: 4 },
  { id: 'SRM004', title: 'Hope and Redemption', date: '2026-03-23', speaker: 'Dr. Michael Chen', hasTranscript: true, hasAudio: true, hasEmbeddings: true, takeawayCount: 6, quoteCount: 5 },
  { id: 'SRM005', title: 'The Journey of Discipleship', date: '2026-03-16', speaker: 'Pastor Sarah Johnson', hasTranscript: true, hasAudio: true, hasEmbeddings: false, takeawayCount: 0, quoteCount: 0 },
];

export function Repository() {
  const [showAdvanced, setShowAdvanced] = useState(false);

  return (
    <PageContainer>
      <PageHeader 
        title="Sermon Library"
        description="Manage artifacts and embeddings for your sermon archive"
      />

      <Section spacing="hi">
        <div className="grid grid-cols-4 gap-4">
          <StatTile label="Total Sermons" value={42} icon={FileText} iconColor="var(--brand-primary)" />
          <StatTile label="Audio Files" value={42} icon={FileAudio} iconColor="var(--success)" />
          <StatTile label="Transcripts" value={42} icon={FileText} iconColor="var(--info)" />
          <StatTile label="Index Ready" value={38} icon={DatabaseIcon} iconColor="var(--index-ready)" />
        </div>
      </Section>

      <Section spacing="hi">
        <Card>
          <button
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="w-full p-4 flex items-center justify-between text-left hover:bg-gray-50 transition-colors"
          >
            <div className="flex items-center gap-3">
              <Folder className="w-5 h-5 text-[var(--text-tertiary)]" />
              <span className="text-sm font-medium text-[var(--text-primary)]">
                Repository Path
              </span>
            </div>
            {showAdvanced ? (
              <ChevronUp className="w-4 h-4 text-[var(--text-tertiary)]" />
            ) : (
              <ChevronDown className="w-4 h-4 text-[var(--text-tertiary)]" />
            )}
          </button>
          
          {showAdvanced && (
            <div className="p-4 border-t border-[var(--border-default)]">
              <code className="text-xs text-[var(--text-secondary)] bg-gray-50 px-2 py-1 rounded font-mono block">
                /var/sermon-insight/data/repository/
              </code>
              <div className="mt-3 font-mono text-xs text-[var(--text-secondary)] space-y-1">
                <div className="ml-2">├─ 📁 audio/</div>
                <div className="ml-2">├─ 📁 transcripts/</div>
                <div className="ml-2">└─ 📁 embeddings/</div>
              </div>
            </div>
          )}
        </Card>
      </Section>

      <Section title="Sermon Artifacts">
        <Card>
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Sermon</TableHead>
                  <TableHead>Insights</TableHead>
                  <TableHead className="text-center">Artifacts</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {mockData.map((row) => (
                  <TableRow key={row.id}>
                    <TableCell>
                      <TitleBlock 
                        title={row.title}
                        hasSpeaker
                        speakerName={row.speaker}
                        hasDate
                        date={row.date}
                        density="compact"
                      />
                      <p className="text-xs text-[var(--text-tertiary)] font-mono mt-1">{row.id}</p>
                    </TableCell>
                    <TableCell className="text-sm text-[var(--text-secondary)]">
                      {row.takeawayCount > 0 && <div>{row.takeawayCount} takeaways</div>}
                      {row.quoteCount > 0 && <div>{row.quoteCount} quotes</div>}
                      {row.takeawayCount === 0 && row.quoteCount === 0 && <span className="text-[var(--text-tertiary)]">—</span>}
                    </TableCell>
                    <TableCell>
                      <div className="flex flex-wrap gap-1.5 justify-center">
                        {row.hasTranscript && <Pill type="transcript">Transcript</Pill>}
                        {row.hasAudio && <Pill type="audio">Audio</Pill>}
                        {row.hasEmbeddings === true && <Pill type="embeddings">Indexed</Pill>}
                        {row.hasEmbeddings === 'generating' && (
                          <span className="text-xs text-[var(--processing)]">Generating...</span>
                        )}
                      </div>
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex items-center justify-end gap-2">
                        <Button variant="ghost" size="sm">Open</Button>
                        {row.hasEmbeddings === false && (
                          <Button variant="outline" size="sm">Generate</Button>
                        )}
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </Card>
      </Section>
    </PageContainer>
  );
}
