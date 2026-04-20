import { useParams, Link } from 'react-router';
import { PageContainer } from '../components/layout/PageContainer';
import { Section } from '../components/layout/Section';
import { Breadcrumb } from '../components/layout/Breadcrumb';
import { MetadataChips } from '../components/sermon/MetadataChips';
import { SectionCard } from '../components/sermon/SectionCard';
import { TakeawayItem } from '../components/sermon/TakeawayItem';
import { QuoteCallout } from '../components/sermon/QuoteCallout';
import { TranscriptPanel } from '../components/sermon/TranscriptPanel';
import { WatchLink } from '../components/sermon/WatchLink';
import { Button } from '../components/ui/button';
import { ArrowLeft } from 'lucide-react';

const mockSermon = {
  id: '1',
  title: 'The Power of Faith in Difficult Times',
  date: 'April 13, 2026',
  duration: '42 min',
  speaker: 'Pastor John Smith',
  series: 'Faith in Action',
  campus: 'Main Campus',
  description: 'In this powerful message, we explore how faith serves as our anchor during life\'s storms. Drawing from biblical examples and modern testimonies, we discover practical ways to strengthen our faith and trust God\'s plan even when we cannot see the path ahead.',
  youtubeUrl: 'https://youtube.com/watch?v=example',
  summary: 'This sermon explores the transformative power of faith during challenging times. Through biblical examples from Abraham, Job, and the apostle Paul, we see how unwavering trust in God leads to spiritual growth and resilience. The message emphasizes that faith is not the absence of doubt, but rather the choice to trust God despite our circumstances.',
  takeaways: [
    'Faith is tested in trials, but trials also strengthen our faith',
    'God\'s timing is perfect, even when we cannot understand it',
    'Community and prayer are essential supports during difficult seasons',
    'Our struggles today are preparing us for tomorrow\'s victories',
  ],
  quotes: [
    'Faith is not the absence of doubt, but the presence of trust in God\'s plan even when we cannot see the path ahead.',
    'The same God who brought you to it will bring you through it.',
    'Your current chapter of difficulty is not your final story.',
  ],
  transcript: `Welcome everyone. Today we're going to talk about the power of faith in difficult times.

[00:00:45] You know, life has a way of testing us. Sometimes the storms come when we least expect them. We lose a job, face a health crisis, or experience broken relationships. In those moments, it's easy to question everything we believe.

[00:02:15] But I want to remind you today that faith is not the absence of doubt. Faith is the choice to trust God even when we can't see the path ahead. Think about Abraham. God called him to leave everything familiar and go to a place he had never seen. That required tremendous faith.

[00:05:30] The same is true for us today. God is calling us to trust Him, even when the circumstances don't make sense. Even when the diagnosis is scary. Even when the bills are piling up. Even when the relationship is falling apart.

[00:08:45] Faith is our anchor in the storm. It's what keeps us grounded when everything around us is shaking. Hebrews 11:1 tells us that faith is confidence in what we hope for and assurance about what we do not see.

[00:12:20] Let me share three key principles about faith during difficult times...

[continues for full 42 minutes]`,
};

export function SermonDetail() {
  const { id } = useParams();

  return (
    <PageContainer>
      <Breadcrumb items={[
        { label: 'Home', path: '/' },
        { label: 'Library', path: '/repository' },
        { label: mockSermon.title }
      ]} />

      <div className="mb-6">
        <Link to="/">
          <Button variant="ghost" className="gap-2">
            <ArrowLeft className="w-4 h-4" />
            Back to Home
          </Button>
        </Link>
      </div>

      {/* Sermon Header */}
      <Section spacing="hi">
        <SectionCard>
          <div className="space-y-4">
            <h1 className="text-[var(--text-primary)]">{mockSermon.title}</h1>
            
            <MetadataChips 
              date={mockSermon.date}
              speaker={mockSermon.speaker}
              series={mockSermon.series}
              campus={mockSermon.campus}
            />

            <WatchLink url={mockSermon.youtubeUrl} />

            <p className="text-[var(--text-secondary)] leading-relaxed">
              {mockSermon.description}
            </p>
          </div>
        </SectionCard>
      </Section>

      {/* Summary */}
      <Section spacing="hi">
        <SectionCard title="Summary">
          <p className="text-[var(--text-primary)] leading-relaxed">
            {mockSermon.summary}
          </p>
        </SectionCard>
      </Section>

      {/* Key Takeaways */}
      <Section spacing="hi">
        <SectionCard title="Key Takeaways">
          <div className="space-y-4">
            {mockSermon.takeaways.map((takeaway, index) => (
              <TakeawayItem key={index} number={index + 1}>
                {takeaway}
              </TakeawayItem>
            ))}
          </div>
        </SectionCard>
      </Section>

      {/* Quotable Lines */}
      <Section title="Quotable Lines" spacing="hi">
        <div className="space-y-3">
          {mockSermon.quotes.map((quote, index) => (
            <QuoteCallout key={index} style="gold">
              {quote}
            </QuoteCallout>
          ))}
        </div>
      </Section>

      {/* Full Transcript */}
      <Section title="Full Transcript">
        <TranscriptPanel transcript={mockSermon.transcript} />
      </Section>
    </PageContainer>
  );
}
