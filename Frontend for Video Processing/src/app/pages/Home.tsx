import { PageContainer } from '../components/layout/PageContainer';
import { PageHeader } from '../components/layout/PageHeader';
import { Section } from '../components/layout/Section';
import { StatTile } from '../components/data/StatTile';
import { TitleBlock } from '../components/sermon/TitleBlock';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Card } from '../components/ui/card';
import { Link } from 'react-router';
import { Video, FileText, Database, Zap, Search, ChevronRight } from 'lucide-react';

interface Sermon {
  id: string;
  title: string;
  date: string;
  speaker: string;
  duration: string;
  series?: string;
}

const mockSermons: Sermon[] = [
  { id: '1', title: 'The Power of Faith in Difficult Times', date: 'April 13, 2026', speaker: 'Pastor John Smith', duration: '42 min', series: 'Faith in Action' },
  { id: '2', title: 'Walking in Grace and Truth', date: 'April 6, 2026', speaker: 'Pastor Sarah Johnson', duration: '38 min', series: 'Living the Gospel' },
  { id: '3', title: 'Understanding Biblical Wisdom', date: 'March 30, 2026', speaker: 'Pastor John Smith', duration: '45 min' },
  { id: '4', title: 'Hope and Redemption', date: 'March 23, 2026', speaker: 'Dr. Michael Chen', duration: '40 min', series: 'Easter Series' },
  { id: '5', title: 'The Journey of Discipleship', date: 'March 16, 2026', speaker: 'Pastor Sarah Johnson', duration: '43 min', series: 'Following Jesus' },
  { id: '6', title: 'Spiritual Growth and Transformation', date: 'March 9, 2026', speaker: 'Pastor John Smith', duration: '39 min' },
];

export function Home() {
  return (
    <PageContainer>
      <PageHeader 
        title="Dashboard"
        description="Your sermon library at a glance"
        actions={
          <Link to="/pipeline">
            <Button>Add Sermon</Button>
          </Link>
        }
      />

      <Section spacing="hi">
        <div className="grid grid-cols-4 gap-4">
          <StatTile label="Total Sermons" value={42} icon={Video} iconColor="var(--brand-primary)" />
          <StatTile label="Transcripts" value={42} icon={FileText} iconColor="var(--success)" />
          <StatTile label="Index Ready" value={38} icon={Database} iconColor="var(--index-ready)" />
          <StatTile label="Processing" value={4} icon={Zap} iconColor="var(--processing)" />
        </div>
      </Section>

      <Section title="Search Across Sermons" spacing="hi">
        <Card className="p-6">
          <form className="flex gap-2">
            <div className="flex-1 relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--text-tertiary)]" />
              <Input 
                placeholder="Ask a ministry question or search for a biblical topic..."
                className="pl-10"
              />
            </div>
            <Link to="/search">
              <Button type="button">Search</Button>
            </Link>
          </form>
        </Card>
      </Section>

      <Section title="Recent Sermons">
        <div className="space-y-3">
          {mockSermons.map((sermon) => (
            <Link
              key={sermon.id}
              to={`/video/${sermon.id}`}
              className="block"
            >
              <Card className="p-4 hover:shadow-md hover:border-[var(--brand-primary)] transition-all group">
                <div className="flex items-center justify-between">
                  <div className="flex-1 min-w-0">
                    <TitleBlock
                      title={sermon.title}
                      hasSpeaker
                      speakerName={sermon.speaker}
                      hasSeries={!!sermon.series}
                      seriesName={sermon.series}
                      hasDate
                      date={sermon.date}
                      density="comfortable"
                    />
                  </div>
                  <ChevronRight className="w-5 h-5 text-[var(--text-tertiary)] group-hover:text-[var(--brand-primary)] transition-colors flex-shrink-0 ml-4" />
                </div>
              </Card>
            </Link>
          ))}
        </div>
      </Section>
    </PageContainer>
  );
}
