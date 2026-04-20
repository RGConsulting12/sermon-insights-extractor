import { useState } from 'react';
import { PageContainer } from '../components/layout/PageContainer';
import { PageHeader } from '../components/layout/PageHeader';
import { Section } from '../components/layout/Section';
import { InlineHelp } from '../components/data/InlineHelp';
import { IndexStatus } from '../components/intel/IndexStatus';
import { RAGAnswerCard } from '../components/intel/RAGAnswerCard';
import { SourceResultRow } from '../components/intel/SourceResultRow';
import { SearchEmpty } from '../components/intel/SearchEmpty';
import { SearchNoResults } from '../components/intel/SearchNoResults';
import { IndexNudge } from '../components/intel/IndexNudge';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Search as SearchIcon } from 'lucide-react';

interface SearchResult {
  id: string;
  sermonTitle: string;
  excerpt: string;
  relevance: number;
  timestamp: string;
  videoId: string;
  date: string;
}

const mockResults: SearchResult[] = [
  {
    id: '1',
    sermonTitle: 'The Power of Faith in Difficult Times',
    excerpt: 'When we face trials and tribulations, our faith becomes the anchor that keeps us grounded. Biblical wisdom teaches us that faith is not the absence of doubt, but the presence of trust in God\'s plan even when we cannot see the path ahead.',
    relevance: 0.94,
    timestamp: '12:34',
    videoId: '1',
    date: 'April 13, 2026',
  },
  {
    id: '2',
    sermonTitle: 'Understanding Biblical Wisdom',
    excerpt: 'True wisdom comes from understanding God\'s word and applying it to our daily lives. The scriptures provide us with timeless principles that guide our decisions and shape our character.',
    relevance: 0.87,
    timestamp: '08:15',
    videoId: '3',
    date: 'March 30, 2026',
  },
  {
    id: '3',
    sermonTitle: 'Walking in Grace and Truth',
    excerpt: 'Grace and truth must work together in our Christian walk. We extend grace to others while standing firm in the truth of God\'s word, creating a balanced approach to ministry and relationships.',
    relevance: 0.79,
    timestamp: '15:42',
    videoId: '2',
    date: 'April 6, 2026',
  },
];

const mockAnswer = `Based on the sermons in your library, faith and perseverance are deeply interconnected. Faith serves as the foundation that sustains us during difficult times, while perseverance is the practical outworking of that faith. The scriptures teach us that trials test our faith, and through perseverance, our character is refined and strengthened. When we trust in God's plan even when we cannot see the path ahead, we demonstrate both faith and perseverance working together.`;

export function Search() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchResult[] | null>(null);
  const [isSearching, setIsSearching] = useState(false);
  const [showPartialIndex, setShowPartialIndex] = useState(false);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    setIsSearching(true);
    setTimeout(() => {
      setResults(mockResults);
      setIsSearching(false);
    }, 800);
  };

  return (
    <PageContainer>
      <div className="flex items-start justify-between mb-8">
        <PageHeader 
          title="Ask Across Sermons"
          description="Search using natural language to find insights across your entire library"
        />
        <IndexStatus status="ready" count={38} />
      </div>

      <Section spacing="hi">
        <form onSubmit={handleSearch} className="space-y-4">
          <div className="flex gap-2">
            <div className="flex-1 relative">
              <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--text-tertiary)]" />
              <Input 
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="What does the Bible teach about faith and perseverance?"
                className="pl-10"
              />
            </div>
            <Button type="submit" disabled={isSearching}>
              {isSearching ? 'Searching...' : 'Search'}
            </Button>
          </div>

          <InlineHelp intent="info">
            <strong>How semantic search works:</strong> Your question is converted into a vector embedding 
            and matched against sermon transcript embeddings. Results are grounded in your actual sermon content 
            and ranked by semantic similarity.
          </InlineHelp>
        </form>
      </Section>

      {showPartialIndex && (
        <Section>
          <IndexNudge missingCount={4} />
        </Section>
      )}

      {results && results.length > 0 && (
        <>
          <Section spacing="hi">
            <RAGAnswerCard 
              answer={mockAnswer}
              sourceCount={results.length}
            />
          </Section>

          <Section title={`Sources (${results.length})`}>
            <div className="space-y-3">
              {results.map((result) => (
                <SourceResultRow
                  key={result.id}
                  sermonTitle={result.sermonTitle}
                  excerpt={result.excerpt}
                  videoId={result.videoId}
                  mode="semantic"
                  relevance={result.relevance}
                  timestamp={result.timestamp}
                  date={result.date}
                />
              ))}
            </div>
          </Section>
        </>
      )}

      {results && results.length === 0 && (
        <Section>
          <SearchNoResults />
        </Section>
      )}

      {!results && !isSearching && (
        <Section>
          <SearchEmpty />
        </Section>
      )}
    </PageContainer>
  );
}
